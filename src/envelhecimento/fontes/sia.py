"""DATASUS - SIA/SUS, Produção Ambulatorial por LOCAL DE RESIDÊNCIA (TABNET).

Complementa o SIH: consultas, exames, quimioterapia, hemodiálise, medicamentos de alto custo
e outros atendimentos que NÃO são internação. Mesmo formulário web do SIH, outra base.

Atenção aos conceitos:
  - "valor aprovado" é o valor da tabela do SUS, não o custo real do atendimento;
  - só uma parte dos registros identifica o paciente (APAC e BPA individualizado). O boletim
    consolidado (BPA-C) não informa idade nem residência: aparece como "Ignorado/exterior" e
    "Não informada". Por isso a tabela por UF e faixa etária cobre apenas parte do valor
    ambulatorial; a parcela coberta é medida ano a ano em `sia_cobertura_ano.csv`;
  - a base é pesada: cada ano é pedido em dois semestres para o servidor não derrubar a conexão.
"""
from __future__ import annotations

import html
import io
import re
import time
import urllib.parse

import pandas as pd

from .. import config
from ..utils import ja_registrado, registrar, requisitar, salvar_csv

URL = "http://tabnet.datasus.gov.br/cgi/tabcgi.exe?sia/cnv/qbuf.def"
PASTA = config.BRUTO / "datasus_sia"
FONTE = "Ministério da Saúde - DATASUS, SIA/SUS (TABNET, produção ambulatorial por local de residência)"

_FILTROS = ["SRegião", "SUnidade_da_Federação", "SProcedimento", "SGrupo_procedimento", "SSubgrupo_proced.",
            "SForma_organização", "SComplexidade", "SFinanciamento", "SRubrica_FAEC", "SFonte_Orçamentária",
            "SRegra_contratual", "SCaráter_Atendiment", "SDocumento_registro", "SFaixa_etária", "SSexo",
            "SProfissional_-_CBO"]
SEMESTRES = {1: range(1, 7), 2: range(7, 13)}

# O SIA usa faixas de 5 anos a partir dos 20; juntamos nas faixas decenais do SIH para poder somar as duas bases.
FAIXAS_SIA = {
    "Menor 1 ano": "00", "1 a 4 anos": "01-04", "5 a 9 anos": "05-09", "10 a 14 anos": "10-14", "15 a 19 anos": "15-19",
    "20 a 24 anos": "20-29", "25 a 29 anos": "20-29", "30 a 34 anos": "30-39", "35 a 39 anos": "30-39",
    "40 a 44 anos": "40-49", "45 a 49 anos": "40-49", "50 a 54 anos": "50-59", "55 a 59 anos": "50-59",
    "60 a 64 anos": "60-69", "65 a 69 anos": "60-69", "70 a 74 anos": "70-79", "75 a 79 anos": "70-79",
    "80 anos e mais": "80+",
}
SEM_IDADE = ["Não informada/não exigida", "Idade com erro"]


def _arquivo(ano: int, semestre: int):
    return PASTA / f"sia_valor_aprovado_{ano}_s{semestre}.html"


def _consultar(ano: int, semestre: int) -> bytes:
    campos = [("Linha", "Unidade_da_Federação"), ("Coluna", "Faixa_etária"), ("Incremento", "Valor_aprovado")]
    campos += [("Arquivos", f"qbuf{ano % 100:02d}{mes:02d}.dbf") for mes in SEMESTRES[semestre]]
    campos += [(f, "TODAS_AS_CATEGORIAS__") for f in _FILTROS]
    campos += [("zeradas", "exibirlz"), ("formato", "prn"), ("mostre", "Mostra")]
    corpo = urllib.parse.urlencode(campos, encoding="latin-1")
    r = requisitar("POST", URL, data=corpo, timeout=240, tentativas=8, espera=20.0,
                   headers={"Content-Type": "application/x-www-form-urlencoded"})
    if b"<PRE>" not in r.content.upper():
        raise RuntimeError(f"TABNET não devolveu tabela para o SIA {ano}, semestre {semestre}")
    return r.content


# --- Medicamentos (grupo de procedimento 06): parte do SIA que já vem com idade em 100% do valor.
# Usada só para conferir, com dado medido, a fatia dos idosos no valor dos medicamentos (decisão D28).
GRUPO_MEDICAMENTOS = "6"            # código da opção "06 Medicamentos" no formulário do TABNET
MEDICAMENTOS_ANOS = config.PERFIL_ANOS


def _arquivo_medicamentos(ano: int):
    return PASTA / f"sia_medicamentos_valor_aprovado_{ano}.html"


def _consultar_medicamentos(ano: int) -> bytes:
    campos = [("Linha", "Unidade_da_Federação"), ("Coluna", "Faixa_etária"), ("Incremento", "Valor_aprovado")]
    campos += [("Arquivos", f"qbuf{ano % 100:02d}{mes:02d}.dbf") for mes in range(1, 13)]
    campos += [(f, GRUPO_MEDICAMENTOS if f == "SGrupo_procedimento" else "TODAS_AS_CATEGORIAS__") for f in _FILTROS]
    campos += [("zeradas", "exibirlz"), ("formato", "prn"), ("mostre", "Mostra")]
    corpo = urllib.parse.urlencode(campos, encoding="latin-1")
    r = requisitar("POST", URL, data=corpo, timeout=240, tentativas=8, espera=20.0,
                   headers={"Content-Type": "application/x-www-form-urlencoded"})
    if b"<PRE>" not in r.content.upper():
        raise RuntimeError(f"TABNET não devolveu tabela para os medicamentos do SIA em {ano}")
    return r.content


def _registrar_medicamentos(arq, ano: int) -> None:
    if not ja_registrado(arq):
        registrar(arq, FONTE, URL, f"conteúdo=Valor aprovado; linha=UF de residência; coluna=Faixa etária; "
                                   f"filtro=Grupo procedimento 06 Medicamentos; período={ano} (12 meses)")


def _registrar(arq, ano: int, semestre: int) -> None:
    if not ja_registrado(arq):
        registrar(arq, FONTE, URL, f"conteúdo=Valor aprovado; linha=UF de residência; coluna=Faixa etária; "
                                   f"período={ano}, {semestre}º semestre (processamento)")


def registrar_existentes() -> None:
    """Anota no MANIFESTO os arquivos que já estão em disco (sem baixar nada)."""
    for ano in config.SIA_ANOS:
        for semestre in SEMESTRES:
            if _arquivo(ano, semestre).exists():
                _registrar(_arquivo(ano, semestre), ano, semestre)


def baixar(forcar: bool = False) -> None:
    PASTA.mkdir(parents=True, exist_ok=True)
    registrar_existentes()
    # do ano mais recente para o mais antigo: se o servidor travar, já temos os anos mais usados
    for ano in sorted(config.SIA_ANOS, key=lambda a: (a > config.PAINEL_FIM, -a)):
        for semestre in SEMESTRES:
            arq = _arquivo(ano, semestre)
            if arq.exists() and not forcar:
                continue
            try:
                arq.write_bytes(_consultar(ano, semestre))
            except RuntimeError as erro:
                # O TABNET costuma travar nesta base. Não derruba o pipeline: segue com o que há e avisa.
                print(f"  AVISO: SIA {ano}/{semestre}º semestre não baixado ({erro}). "
                      "Rode de novo mais tarde; o que já veio fica guardado.")
                return
            _registrar(arq, ano, semestre)
            print(f"    {arq.name}", flush=True)
            time.sleep(1.0)
        print(f"  SIA {ano} ok")
    for ano in MEDICAMENTOS_ANOS:
        arq = _arquivo_medicamentos(ano)
        if arq.exists() and not forcar:
            _registrar_medicamentos(arq, ano)
            continue
        try:
            arq.write_bytes(_consultar_medicamentos(ano))
        except RuntimeError as erro:
            print(f"  AVISO: medicamentos do SIA {ano} não baixados ({erro}).")
            return
        _registrar_medicamentos(arq, ano)
        print(f"    {arq.name}", flush=True)


def ler_tabela(ano: int, semestre: int | None = None, arquivo=None) -> pd.DataFrame:
    """Converte a página do TABNET em tabela longa. A linha "Ignorado/exterior" é mantida com cod_uf = 0."""
    texto = (arquivo or _arquivo(ano, semestre)).read_bytes().decode("latin-1")
    bloco = html.unescape(re.search(r"<PRE>(.*?)</PRE>", texto, flags=re.S | re.I).group(1))
    linhas = [l for l in bloco.splitlines() if l.strip().startswith('"')]
    tab = pd.read_csv(io.StringIO("\n".join(linhas)), sep=";", dtype=str)
    tab = tab.rename(columns={tab.columns[0]: "uf"})
    tab["cod_uf"] = pd.to_numeric(tab["uf"].str.extract(r"^(\d{2}) ")[0], errors="coerce")
    tab = tab.dropna(subset=["cod_uf"]).drop(columns=["uf", "Total"])       # descarta a linha "Total"
    longo = tab.melt(id_vars="cod_uf", var_name="faixa_original", value_name="valor_sia")
    longo["valor_sia"] = (longo["valor_sia"].str.strip().replace("-", "0")
                          .str.replace(".", "", regex=False).str.replace(",", ".", regex=False).astype(float))
    longo["cod_uf"] = longo["cod_uf"].astype(int)
    longo["ano"] = ano
    return longo


def limpar() -> dict[str, pd.DataFrame]:
    anos = [a for a in config.SIA_ANOS if all(_arquivo(a, s).exists() for s in SEMESTRES)]
    faltando = sorted(set(config.SIA_ANOS) - set(anos))
    # O TABNET oscila muito nesta base. O pipeline segue com os anos completos que existirem,
    # desde que o último ano do painel esteja entre eles, e avisa quais faltam.
    assert config.PAINEL_FIM in anos, f"SIA de {config.PAINEL_FIM} ausente: rode o pipeline com --coletar"
    if faltando:
        print(f"  AVISO: SIA ainda sem os anos {faltando}; rode o pipeline com --coletar para completar")
    longo = pd.concat([ler_tabela(a, s) for a in anos for s in SEMESTRES], ignore_index=True)
    longo = longo.groupby(["cod_uf", "ano", "faixa_original"], as_index=False)["valor_sia"].sum()  # soma os semestres

    desconhecidas = set(longo["faixa_original"]) - set(FAIXAS_SIA) - set(SEM_IDADE)
    assert not desconhecidas, f"Faixas etárias inesperadas no SIA: {desconhecidas}"

    # --- cobertura: quanto do valor ambulatorial tem UF de residência E idade conhecidas
    tem_uf = longo["cod_uf"].isin(config.CODIGOS_UF)
    tem_idade = longo["faixa_original"].isin(FAIXAS_SIA)
    cobertura = pd.DataFrame({
        "valor_sia_total": longo.groupby("ano")["valor_sia"].sum(),
        "valor_sia_com_idade": longo[tem_idade].groupby("ano")["valor_sia"].sum(),
        "valor_sia_identificado": longo[tem_uf & tem_idade].groupby("ano")["valor_sia"].sum(),
    }).reset_index()
    cobertura["pct_sia_identificado"] = 100 * cobertura["valor_sia_identificado"] / cobertura["valor_sia_total"]

    # --- tabela principal: só o que tem UF e idade, nas mesmas faixas do SIH
    ident = longo[tem_uf & tem_idade].copy()
    ident["faixa_etaria"] = ident["faixa_original"].map(FAIXAS_SIA)
    tab = ident.groupby(["cod_uf", "ano", "faixa_etaria"], as_index=False)["valor_sia"].sum()
    assert not tab.duplicated(["cod_uf", "ano", "faixa_etaria"]).any()
    assert tab.groupby("ano")["cod_uf"].nunique().eq(27).all(), "Faltam UFs em algum ano do SIA"

    salvar_csv(tab, config.INTERMEDIARIO / "sia_uf_ano_faixa.csv")
    salvar_csv(cobertura, config.INTERMEDIARIO / "sia_cobertura_ano.csv")
    saida = {"sia": tab, "cobertura": cobertura}

    # --- medicamentos (grupo 06): valor por UF, ano e faixa etária, para conferir a fatia dos idosos
    anos_med = [a for a in MEDICAMENTOS_ANOS if _arquivo_medicamentos(a).exists()]
    if anos_med:
        for a in anos_med:
            _registrar_medicamentos(_arquivo_medicamentos(a), a)
        med = pd.concat([ler_tabela(a, arquivo=_arquivo_medicamentos(a)) for a in anos_med], ignore_index=True)
        med = med[med["cod_uf"].isin(config.CODIGOS_UF) & med["faixa_original"].isin(FAIXAS_SIA)].copy()
        med["faixa_etaria"] = med["faixa_original"].map(FAIXAS_SIA)
        med = (med.groupby(["cod_uf", "ano", "faixa_etaria"], as_index=False)["valor_sia"].sum()
                  .rename(columns={"valor_sia": "valor_sia_medicamentos"}))
        assert med.groupby("ano")["cod_uf"].nunique().eq(27).all(), "Faltam UFs nos medicamentos do SIA"
        salvar_csv(med, config.INTERMEDIARIO / "sia_medicamentos_uf_ano_faixa.csv")
        saida["medicamentos"] = med
    return saida
