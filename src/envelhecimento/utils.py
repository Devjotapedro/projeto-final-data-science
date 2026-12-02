"""Funções de apoio: download com novas tentativas e registro de proveniência."""
from __future__ import annotations

import hashlib
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

from . import config

CABECALHOS = {"User-Agent": "projeto-academico-ciencia-de-dados/1.0"}


def requisitar(metodo: str, url: str, tentativas: int = 5, espera: float = 3.0, **kwargs) -> requests.Response:
    """Faz uma requisição HTTP repetindo em caso de falha (os portais públicos oscilam)."""
    kwargs.setdefault("timeout", 180)
    kwargs.setdefault("headers", CABECALHOS)
    ultimo_erro: Exception | None = None
    for i in range(tentativas):
        try:
            resposta = requests.request(metodo, url, **kwargs)
            resposta.raise_for_status()
            return resposta
        except requests.RequestException as erro:  # rede instável, erro 5xx, limite de requisições
            ultimo_erro = erro
            time.sleep(espera * (i + 1))
    raise RuntimeError(f"Falha ao acessar {url}: {ultimo_erro}")


def registrar(arquivo: Path, fonte: str, url: str, observacao: str = "") -> None:
    """Anota no MANIFESTO de onde veio cada arquivo bruto, quando, e sua impressão digital (SHA-256)."""
    if os.environ.get("SEM_MANIFESTO"):  # usado só quando duas coletas rodam ao mesmo tempo
        return
    conteudo = arquivo.read_bytes()
    linha = {
        "arquivo": arquivo.relative_to(config.BRUTO).as_posix(),
        "fonte": fonte,
        "url": url,
        "data_acesso_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
        "bytes": len(conteudo),
        "sha256": hashlib.sha256(conteudo).hexdigest(),
        "observacao": observacao,
    }
    if config.MANIFESTO.exists():
        manifesto = pd.read_csv(config.MANIFESTO)
        manifesto = manifesto[manifesto["arquivo"] != linha["arquivo"]]
    else:
        manifesto = pd.DataFrame()
    manifesto = pd.concat([manifesto, pd.DataFrame([linha])], ignore_index=True)
    manifesto.sort_values("arquivo").to_csv(config.MANIFESTO, index=False)


def ja_registrado(arquivo: Path) -> bool:
    if not config.MANIFESTO.exists():
        return False
    return arquivo.relative_to(config.BRUTO).as_posix() in set(pd.read_csv(config.MANIFESTO)["arquivo"])


def salvar_csv(df: pd.DataFrame, caminho: Path) -> Path:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(caminho, index=False, float_format="%.6f")
    print(f"  -> {caminho.relative_to(config.RAIZ).as_posix()}  ({len(df):,} linhas x {df.shape[1]} colunas)")
    return caminho
