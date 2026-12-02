"""DATASUS - SIH/SUS, Morbidade Hospitalar por LOCAL DE RESIDÊNCIA (TABNET).

O TABNET não tem API: é um formulário web. Este módulo envia o mesmo formulário que uma
pessoa preencheria no navegador (linha = UF, coluna = faixa etária, um conteúdo por vez,
12 meses de um ano) e guarda a resposta original.

Atenção aos conceitos:
  - cada registro é uma INTERNAÇÃO (AIH aprovada), não uma pessoa: quem interna 3 vezes conta 3;
  - o ano é o de PROCESSAMENTO da AIH (padrão do TABNET), próximo mas não idêntico ao do atendimento;
  - "valor total" é o valor aprovado e pago pela tabela do SUS, não o custo real do hospital;
  - só cobre internações financiadas pelo SUS (rede privada/planos ficam de fora).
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

URL = "http://tabnet.datasus.gov.br/cgi/tabcgi.exe?sih/cnv/nruf.def"
PASTA = config.BRUTO / "datasus_sih"
FONTE = "Ministério da Saúde - DATASUS, SIH/SUS (TABNET, morbidade hospitalar por local de residência)"

# nome do conteúdo no formulário -> nome da nossa coluna
MEDIDAS = {
    "Internações": "internacoes",
    "Valor_total": "valor_sih",
    "Dias_permanência": "dias_permanencia",
    "Óbitos": "obitos_hospitalares",
}
_FILTROS = ["SRegião", "SUnidade_da_Federação", "SCaráter_atendimento", "SRegime", "SCapítulo_CID-10",
            "SLista_Morb__CID-10", "SFaixa_Etária_1", "SFaixa_Etária_2", "SSexo", "SCor/raça"]


def _arquivo(medida: str, ano: int):
    return PASTA / f"sih_{MEDIDAS[medida]}_{ano}.html"


def _consultar(medida: str, ano: int) -> bytes:
    campos = [("Linha", "Unidade_da_Federação"), ("Coluna", "Faixa_Etária_1"), ("Incremento", medida)]
    campos += [("Arquivos", f"nruf{ano % 100:02d}{mes:02d}.dbf") for mes in range(1, 13)]
    campos += [(f, "TODAS_AS_CATEGORIAS__") for f in _FILTROS]
    campos += [("zeradas", "exibirlz"), ("formato", "prn"), ("mostre", "Mostra")]
    corpo = urllib.parse.urlencode(campos, encoding="latin-1")  # o servidor espera ISO-8859-1
    r = requisitar("POST", URL, data=corpo, headers={"Content-Type": "application/x-www-form-urlencoded"})
    if b"<PRE>" not in r.content.upper():
        raise RuntimeError(f"TABNET não devolveu tabela para {medida}/{ano}")
    return r.content


def baixar(forcar: bool = False) -> None:
    PASTA.mkdir(parents=True, exist_ok=True)
    for ano in config.SIH_ANOS:
        for medida in MEDIDAS:
            arq = _arquivo(medida, ano)
            if not arq.exists() or forcar:
                arq.write_bytes(_consultar(medida, ano))
                time.sleep(1.0)
            if not ja_registrado(arq):
                registrar(arq, FONTE, URL, f"conteúdo={medida}; linha=UF de residência; coluna=Faixa Etária 1; "
                                           f"período=jan-dez/{ano} (processamento)")
        print(f"  SIH {ano} ok")


def ler_tabela(medida: str, ano: int) -> pd.DataFrame:
    """Converte a resposta do TABNET (texto separado por ';' dentro de uma página HTML) em tabela longa."""
    texto = _arquivo(medida, ano).read_bytes().decode("latin-1")
    bloco = re.search(r"<PRE>(.*?)</PRE>", texto, flags=re.S | re.I).group(1)
    bloco = html.unescape(bloco)  # "Rond&ocirc;nia" -> "Rondônia"
    linhas = [l for l in bloco.splitlines() if l.strip().startswith('"')]
    tab = pd.read_csv(io.StringIO("\n".join(linhas)), sep=";", dtype=str)
    tab = tab.rename(columns={tab.columns[0]: "uf"})

    # A 1ª coluna mistura código e nome ("24 Rio Grande do Norte"); há ainda as linhas "Total" e "00 Ignorado/exterior".
    tab["cod_uf"] = pd.to_numeric(tab["uf"].str.extract(r"^(\d{2}) ")[0], errors="coerce")
    tab = tab[tab["cod_uf"].isin(config.CODIGOS_UF)].drop(columns=["uf", "Total"])
    longo = tab.melt(id_vars="cod_uf", var_name="faixa_original", value_name="valor")
    # "-" significa zero; números usam vírgula decimal (padrão brasileiro) e não têm separador de milhar.
    longo["valor"] = (longo["valor"].str.strip().replace("-", "0")
                      .str.replace(".", "", regex=False).str.replace(",", ".", regex=False).astype(float))
    longo["cod_uf"] = longo["cod_uf"].astype(int)
    longo["ano"] = ano
    longo["medida"] = MEDIDAS[medida]
    return longo


def limpar() -> dict[str, pd.DataFrame]:
    partes = [ler_tabela(m, a) for a in config.SIH_ANOS for m in MEDIDAS if _arquivo(m, a).exists()]
    longo = pd.concat(partes, ignore_index=True)

    # "Idade ignorada" não pode ser atribuída a nenhuma faixa: medimos o tamanho e descartamos.
    ignorada = longo["faixa_original"] == "Idade ignorada"
    perda = longo[ignorada & (longo["medida"] == "internacoes")]["valor"].sum()
    total = longo[longo["medida"] == "internacoes"]["valor"].sum()
    print(f"  internações com idade ignorada descartadas: {perda:,.0f} de {total:,.0f} ({perda / total:.4%})")
    longo = longo[~ignorada].copy()

    desconhecidas = set(longo["faixa_original"]) - set(config.FAIXAS_SIH)
    assert not desconhecidas, f"Faixas etárias inesperadas no SIH: {desconhecidas}"
    longo["faixa_etaria"] = longo["faixa_original"].map(lambda f: config.FAIXAS_SIH[f][0])

    tab = (longo.pivot_table(index=["cod_uf", "ano", "faixa_etaria"], columns="medida", values="valor", aggfunc="sum")
                .rename_axis(columns=None).reset_index())
    assert not tab.duplicated(["cod_uf", "ano", "faixa_etaria"]).any()
    assert tab.groupby("ano")["cod_uf"].nunique().eq(27).all(), "Faltam UFs em algum ano do SIH"
    incompletos = sorted(tab.loc[tab.isna().any(axis=1), "ano"].unique())
    assert not incompletos, f"Download do SIH incompleto para {incompletos}: rode o pipeline com --coletar"
    for c in ("internacoes", "dias_permanencia", "obitos_hospitalares"):
        tab[c] = tab[c].round().astype("int64")
    salvar_csv(tab, config.INTERMEDIARIO / "sih_uf_ano_faixa.csv")
    return {"sih": tab}
