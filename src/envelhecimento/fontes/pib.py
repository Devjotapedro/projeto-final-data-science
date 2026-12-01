"""PIB a preços correntes: por UF (IBGE/SIDRA tabela 5938) e do Brasil (Banco Central, série 1207)."""
from __future__ import annotations

import json

import pandas as pd

from .. import config
from ..utils import registrar, requisitar, salvar_csv

URL_UF = "https://apisidra.ibge.gov.br/values/t/5938/n3/all/v/37/p/all"
URL_BR = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.1207/dados?formato=json"
ARQ_UF = config.BRUTO / "ibge_pib" / "sidra_5938_pib_uf.json"
ARQ_BR = config.BRUTO / "bcb_pib" / "sgs_1207_pib_brasil_anual.json"


def baixar(forcar: bool = False) -> None:
    for arq, url, fonte in ((ARQ_UF, URL_UF, "IBGE - SIDRA tabela 5938 (PIB a preços correntes por UF)"),
                            (ARQ_BR, URL_BR, "Banco Central - SGS 1207 (PIB anual do Brasil, R$ correntes)")):
        if arq.exists() and not forcar:
            continue
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_bytes(requisitar("GET", url).content)
        registrar(arq, fonte, url)


def limpar() -> dict[str, pd.DataFrame]:
    registros = json.loads(ARQ_UF.read_text(encoding="utf-8"))[1:]
    uf = pd.DataFrame({
        "cod_uf": [int(r["D1C"]) for r in registros],
        "ano": [int(r["D3C"]) for r in registros],
        # a fonte publica em MIL reais; convertemos para reais
        "pib_nominal": pd.to_numeric([r["V"] for r in registros], errors="coerce") * 1_000,
    })
    assert not uf.duplicated(["cod_uf", "ano"]).any()
    assert set(uf["cod_uf"]) == set(config.CODIGOS_UF)

    br = pd.DataFrame(json.loads(ARQ_BR.read_text(encoding="utf-8")))
    br = pd.DataFrame({"ano": pd.to_datetime(br["data"], dayfirst=True).dt.year,
                       "pib_brasil_nominal": pd.to_numeric(br["valor"])})

    salvar_csv(uf, config.INTERMEDIARIO / "pib_uf_ano.csv")
    salvar_csv(br, config.INTERMEDIARIO / "pib_brasil_ano.csv")
    return {"uf": uf, "brasil": br}
