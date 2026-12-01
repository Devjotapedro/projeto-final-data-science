"""Tesouro Nacional - Resultado do Tesouro Nacional (RTN), série histórica mensal.

Daqui saem as contas do Regime Geral de Previdência Social (RGPS, o "INSS"):
arrecadação líquida, benefícios pagos e, pela diferença, o resultado previdenciário.
A série é NACIONAL: não existe por estado e nunca deve ser repetida para cada UF.
"""
from __future__ import annotations

import pandas as pd

from .. import config
from ..utils import ja_registrado, registrar, requisitar, salvar_csv

CKAN = "https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show?id=resultado-do-tesouro-nacional"
ARQUIVO = config.BRUTO / "tesouro_rtn" / "rtn_serie_historica_mensal.xlsx"
FONTE = "Tesouro Nacional - Resultado do Tesouro Nacional (série histórica)"
ABA = "1.1"  # Resultado primário do Governo Central, mensal, R$ milhões, valores correntes

# trecho do rótulo da linha na planilha -> nome da nossa coluna
LINHAS = {
    "Arrecadação Líquida para o RGPS": "rgps_arrecadacao",
    "Benefícios Previdenciários": "rgps_beneficios",
    "Benefícios de Prestação Continuada da LOAS/RMV": "bpc_loas",
}


def baixar(forcar: bool = False) -> None:
    if ARQUIVO.exists() and not forcar and ja_registrado(ARQUIVO):
        return
    # O nome do arquivo muda todo mês (ex.: seriehistoricaout26.xlsx); o catálogo informa o endereço atual.
    recursos = requisitar("GET", CKAN).json()["result"]["resources"]
    url = next(r["url"] for r in recursos if "Série Histórica" in r["name"] and r["format"].upper() == "XLSX")
    if not ARQUIVO.exists() or forcar:
        ARQUIVO.parent.mkdir(parents=True, exist_ok=True)
        ARQUIVO.write_bytes(requisitar("GET", url).content)
    registrar(ARQUIVO, FONTE, url, "Planilha completa; usamos a aba 1.1 (valores correntes, R$ milhões)")


def ler_mensal() -> pd.DataFrame:
    bruto = pd.read_excel(ARQUIVO, sheet_name=ABA, header=None)
    # A linha de cabeçalho é a que começa com "Discriminação"; as datas estão nas colunas seguintes.
    linha_cab = bruto.index[bruto[0].astype(str).str.strip() == "Discriminação"][0]
    datas = pd.to_datetime(bruto.loc[linha_cab, 1:], errors="coerce")
    colunas = datas.dropna().index
    rotulos = bruto[0].astype(str).str.strip()

    series = {}
    for trecho, nome in LINHAS.items():
        achadas = bruto.index[rotulos.str.contains(trecho, regex=False)]
        assert len(achadas) == 1, f"Esperava 1 linha para '{trecho}', achei {len(achadas)}"
        series[nome] = pd.to_numeric(bruto.loc[achadas[0], colunas], errors="coerce").values
    mensal = pd.DataFrame(series)
    mensal.insert(0, "data", datas.loc[colunas].values)
    mensal["ano"] = mensal["data"].dt.year
    mensal["mes"] = mensal["data"].dt.month
    valores = list(LINHAS.values())
    mensal[valores] = mensal[valores] * 1_000_000  # de R$ milhões para reais
    return mensal.dropna(subset=["rgps_arrecadacao", "rgps_beneficios"])


def limpar() -> dict[str, pd.DataFrame]:
    mensal = ler_mensal()
    mensal["rgps_resultado"] = mensal["rgps_arrecadacao"] - mensal["rgps_beneficios"]
    salvar_csv(mensal.drop(columns="data"), config.INTERMEDIARIO / "rgps_mensal.csv")
    return {"mensal": mensal}
