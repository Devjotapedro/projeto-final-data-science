"""IBGE - malha das UFs em GeoJSON (para os mapas da análise exploratória)."""
from __future__ import annotations

from .. import config
from ..utils import registrar, requisitar

URL = ("https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR"
       "?formato=application/vnd.geo+json&qualidade=minima&intrarregiao=UF")
ARQUIVO = config.BRUTO / "ibge_malha" / "ufs.geojson"


def baixar(forcar: bool = False) -> None:
    if ARQUIVO.exists() and not forcar:
        return
    ARQUIVO.parent.mkdir(parents=True, exist_ok=True)
    ARQUIVO.write_bytes(requisitar("GET", URL).content)
    registrar(ARQUIVO, "IBGE - API de malhas geográficas", URL, "Polígonos das 27 UFs (campo codarea = código IBGE)")
