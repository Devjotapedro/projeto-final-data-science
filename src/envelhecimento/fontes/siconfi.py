"""Tesouro Nacional - SICONFI (finanças dos GOVERNOS ESTADUAIS).

Três demonstrativos, todos do ente "Governo do Estado" (não inclui municípios nem União):
  - DCA Anexo I-C: receitas orçamentárias realizadas
  - DCA Anexo I-E: despesas por função (10 = Saúde, 09 = Previdência Social)
  - RGF Anexo 02: dívida consolidada líquida e receita corrente líquida
"""
from __future__ import annotations

import time

import pandas as pd

from .. import config
from ..utils import registrar, requisitar, salvar_csv

API = "https://apidatalake.tesouro.gov.br/ords/siconfi/tt"
PASTA = config.BRUTO / "siconfi"
FONTE = "Tesouro Nacional - SICONFI (API de dados abertos)"


def _paginar(rota: str, parametros: dict) -> list[dict]:
    itens, deslocamento = [], 0
    while True:
        r = requisitar("GET", f"{API}/{rota}", params={**parametros, "offset": deslocamento}).json()
        itens.extend(r.get("items", []))
        if not r.get("hasMore"):
            return itens
        deslocamento += r.get("limit", 5000)


def _baixar_ano(nome: str, rota: str, parametros: dict, forcar: bool) -> None:
    """Baixa um demonstrativo de um ano para as 27 UFs e guarda tudo (sem filtrar) em um CSV compactado."""
    arquivo = PASTA / f"{nome}.csv.gz"
    if arquivo.exists() and not forcar:
        return
    partes = []
    for cod in config.CODIGOS_UF:
        partes.extend(_paginar(rota, {**parametros, "id_ente": cod}))
        time.sleep(0.3)  # a API limita a frequência de chamadas
    PASTA.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(partes).to_csv(arquivo, index=False)
    registrar(arquivo, FONTE, f"{API}/{rota}", f"parâmetros: {parametros}; 27 governos estaduais")
    print(f"  {nome}: {len(partes):,} linhas")


def baixar(forcar: bool = False) -> None:
    for ano in config.SICONFI_ANOS:
        _baixar_ano(f"dca_anexo_I-C_receitas_{ano}", "dca", {"an_exercicio": ano, "no_anexo": "DCA-Anexo I-C"}, forcar)
        _baixar_ano(f"dca_anexo_I-E_despesas_funcao_{ano}", "dca", {"an_exercicio": ano, "no_anexo": "DCA-Anexo I-E"}, forcar)
    for ano in config.RGF_ANOS:
        _baixar_ano(f"rgf_anexo_02_divida_{ano}", "rgf",
                    {"an_exercicio": ano, "in_periodicidade": "Q", "nr_periodo": 3, "co_tipo_demonstrativo": "RGF",
                     "no_anexo": "RGF-Anexo 02", "co_esfera": "E", "co_poder": "E"}, forcar)


def _ler(prefixo: str) -> pd.DataFrame:
    arquivos = sorted(PASTA.glob(f"{prefixo}_*.csv.gz"))
    return pd.concat([pd.read_csv(a) for a in arquivos], ignore_index=True)


def _limpar_receitas() -> pd.DataFrame:
    bruto = _ler("dca_anexo_I-C_receitas")
    # O plano de contas mudou em 2018: o código passou de "1.0.0.0.00.00.00" para "1.0.0.0.00.0.0"
    # e "Receita Tributária" virou "Impostos, Taxas e Contribuições de Melhoria".
    # Os 4 primeiros níveis do código se mantêm, então identificamos as contas por eles.
    contas = {
        r"^RO1\.0\.0\.0\.00(\.0+)+$": "receita_corrente",
        r"^RO1\.1\.0\.0\.00(\.0+)+$": "receita_tributaria",
        r"^RO1\.7\.0\.0\.00(\.0+)+$": "transferencias_correntes",
    }
    bruto["variavel"] = pd.NA
    for padrao, nome in contas.items():
        bruto.loc[bruto["cod_conta"].astype(str).str.match(padrao), "variavel"] = nome
    sel = bruto.dropna(subset=["variavel"]).copy()
    sel["tipo"] = sel["coluna"].map(lambda c: "bruta" if c.startswith("Receitas Brutas") else "deducoes")
    tab = (sel.groupby(["cod_ibge", "exercicio", "variavel", "tipo"])["valor"].sum()
              .unstack(["variavel", "tipo"]).fillna(0.0))
    saida = pd.DataFrame({
        "receita_corrente_bruta": tab[("receita_corrente", "bruta")],
        # deduções = repasses constitucionais aos municípios + FUNDEB + outras: dinheiro que passa pelo
        # caixa do estado mas não fica com ele
        "deducoes_receita_corrente": tab[("receita_corrente", "deducoes")],
        "receita_tributaria_bruta": tab[("receita_tributaria", "bruta")],
        "transferencias_correntes_bruta": tab[("transferencias_correntes", "bruta")],
    })
    saida["receita_corrente"] = saida["receita_corrente_bruta"] - saida["deducoes_receita_corrente"]
    return saida.rename_axis(["cod_uf", "ano"]).reset_index()


def _limpar_despesas() -> pd.DataFrame:
    bruto = _ler("dca_anexo_I-E_despesas_funcao")
    contas = {
        "10 - Saúde": "desp_saude",
        "09 - Previdência Social": "desp_previdencia_estadual",
    }
    estagios = {"Despesas Empenhadas": "empenhada", "Despesas Liquidadas": "liquidada", "Despesas Pagas": "paga"}
    sel = bruto[bruto["conta"].isin(contas) & bruto["coluna"].isin(estagios)].copy()
    sel["nome"] = sel["conta"].map(contas) + "_" + sel["coluna"].map(estagios)
    assert not sel.duplicated(["cod_ibge", "exercicio", "nome"]).any(), "conta duplicada no Anexo I-E"
    tab = sel.pivot(index=["cod_ibge", "exercicio"], columns="nome", values="valor")
    return tab.rename_axis(columns=None).rename_axis(["cod_uf", "ano"]).reset_index()


# subfunções da função 10 (Saúde): código da conta -> nome do grupo
SUBFUNCOES_SAUDE = {
    "10.301": "Atenção básica",
    "10.302": "Assistência hospitalar e ambulatorial",
    "10.303": "Suporte profilático e terapêutico",
    "10.304": "Vigilância em saúde",
    "10.305": "Vigilância em saúde",
    "10.306": "Alimentação e nutrição",
    "10.122": "Administração geral",
}
DEMAIS_SUBFUNCOES = "Demais subfunções"


def _limpar_subfuncoes() -> pd.DataFrame:
    """Em que o governo estadual gasta dentro da função Saúde (despesa empenhada, por subfunção)."""
    bruto = _ler("dca_anexo_I-E_despesas_funcao")
    # linhas da função 10 abaixo do total: "10.301 - Atenção Básica", ..., e o resíduo "FU10 - Demais Subfunções"
    eh_sub = bruto["conta"].astype(str).str.match(r"^(10\.\d{3} |FU10 )")
    sel = bruto[eh_sub & (bruto["coluna"] == "Despesas Empenhadas")].copy()
    sel["subfuncao"] = sel["conta"].str[:6].map(SUBFUNCOES_SAUDE).fillna(DEMAIS_SUBFUNCOES)
    tab = (sel.groupby(["cod_ibge", "exercicio", "subfuncao"], as_index=False)["valor"].sum()
              .rename(columns={"cod_ibge": "cod_uf", "exercicio": "ano", "valor": "desp_subfuncao"}))

    # conferência: as subfunções somam exatamente o total da função Saúde
    total = bruto[(bruto["conta"] == "10 - Saúde") & (bruto["coluna"] == "Despesas Empenhadas")]
    total = total.set_index(["cod_ibge", "exercicio"])["valor"]
    soma = tab.groupby(["cod_uf", "ano"])["desp_subfuncao"].sum()
    desvio = (soma / total.rename_axis(["cod_uf", "ano"]) - 1).abs().max()
    assert desvio < 1e-6, f"Subfunções não somam o total da função Saúde (desvio {desvio:.4%})"
    return tab


def _limpar_divida() -> pd.DataFrame:
    bruto = _ler("rgf_anexo_02_divida")
    # Só o fechamento do ano (3º quadrimestre): é a posição de 31 de dezembro.
    sel = bruto[bruto["coluna"].astype(str).str.contains("3º Quadrimestre")].copy()
    contas = {"DividaConsolidadaLiquida": "divida_consolidada_liquida", "RGF2ReceitaCorrenteLiquida": "receita_corrente_liquida"}
    sel = sel[sel["cod_conta"].isin(contas)]
    sel["nome"] = sel["cod_conta"].map(contas)
    tab = sel.groupby(["cod_ibge", "exercicio", "nome"])["valor"].first().unstack("nome")
    return tab.rename_axis(columns=None).rename_axis(["cod_uf", "ano"]).reset_index()


def limpar() -> dict[str, pd.DataFrame]:
    receitas, despesas, divida = _limpar_receitas(), _limpar_despesas(), _limpar_divida()
    fiscal = receitas.merge(despesas, on=["cod_uf", "ano"], how="outer", validate="one_to_one")
    fiscal = fiscal.merge(divida, on=["cod_uf", "ano"], how="left", validate="one_to_one")
    fiscal = fiscal.sort_values(["cod_uf", "ano"]).reset_index(drop=True)
    assert not fiscal.duplicated(["cod_uf", "ano"]).any()
    salvar_csv(fiscal, config.INTERMEDIARIO / "fiscal_uf_ano.csv")
    subfuncoes = _limpar_subfuncoes()
    salvar_csv(subfuncoes, config.INTERMEDIARIO / "saude_subfuncao_uf_ano.csv")
    return {"fiscal": fiscal, "subfuncoes": subfuncoes}
