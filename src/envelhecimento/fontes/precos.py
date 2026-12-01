"""IBGE/SIDRA - IPCA (número-índice mensal, tabela 1737). Usado para tirar o efeito da inflação."""
from __future__ import annotations

import json

import pandas as pd

from .. import config
from ..utils import registrar, requisitar, salvar_csv

URL = "https://apisidra.ibge.gov.br/values/t/1737/n1/all/v/2266/p/all"
ARQUIVO = config.BRUTO / "ibge_ipca" / "sidra_1737_ipca_numero_indice.json"
FONTE = "IBGE - SIDRA tabela 1737 (IPCA, número-índice, dez/1993 = 100)"


def baixar(forcar: bool = False) -> None:
    if ARQUIVO.exists() and not forcar:
        return
    ARQUIVO.parent.mkdir(parents=True, exist_ok=True)
    ARQUIVO.write_bytes(requisitar("GET", URL).content)
    registrar(ARQUIVO, FONTE, URL, "Série mensal completa")


def limpar() -> dict[str, pd.DataFrame]:
    registros = json.loads(ARQUIVO.read_text(encoding="utf-8"))[1:]  # o 1º item é o cabeçalho
    mensal = pd.DataFrame({
        "ano": [int(r["D3C"][:4]) for r in registros],
        "mes": [int(r["D3C"][4:]) for r in registros],
        # meses sem valor vêm como "..." na API: viram ausentes e são descartados
        "ipca_indice": pd.to_numeric([r["V"] for r in registros], errors="coerce"),
    }).dropna()

    anual = mensal.groupby("ano").agg(ipca_indice_medio=("ipca_indice", "mean"), meses=("mes", "count")).reset_index()
    anual = anual[anual["meses"] == 12].drop(columns="meses")  # só anos completos
    base = anual.loc[anual["ano"] == config.ANO_BASE_PRECOS, "ipca_indice_medio"].item()
    # deflator: por quanto multiplicar um valor do ano X para expressá-lo em reais do ano-base
    anual["deflator"] = base / anual["ipca_indice_medio"]
    mensal["deflator"] = base / mensal["ipca_indice"]

    salvar_csv(mensal, config.INTERMEDIARIO / "ipca_mensal.csv")
    salvar_csv(anual, config.INTERMEDIARIO / "ipca_anual.csv")
    return {"mensal": mensal, "anual": anual}
