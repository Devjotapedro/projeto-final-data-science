"""Ponto de entrada: roda o projeto do dado bruto às tabelas finais.

    python -m envelhecimento.pipeline              # limpa + constrói + valida (usa data/raw já baixado)
    python -m envelhecimento.pipeline --coletar    # baixa o que estiver faltando em data/raw e segue
    python -m envelhecimento.pipeline --coletar --forcar   # baixa tudo de novo (versões mais recentes)
"""
from __future__ import annotations

import argparse

from . import config, dicionario, features, validacao
from .fontes import malha, pib, populacao, precos, rgps, sia, siconfi, sih

FONTES = [populacao, precos, pib, sih, sia, siconfi, rgps]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--coletar", action="store_true", help="baixa os dados brutos que faltarem")
    ap.add_argument("--forcar", action="store_true", help="com --coletar, baixa de novo mesmo o que já existe")
    args = ap.parse_args()
    config.garantir_pastas()

    if args.coletar:
        print("[1/4] Coleta")
        for fonte in FONTES + [malha]:
            print(f" {fonte.__name__.split('.')[-1]}")
            fonte.baixar(forcar=args.forcar)
    else:
        print("[1/4] Coleta: pulada (usando data/raw existente)")

    print("[2/4] Limpeza e padronização (data/raw -> data/interim)")
    for fonte in FONTES:
        print(f" {fonte.__name__.split('.')[-1]}")
        fonte.limpar()

    print("[3/4] Engenharia de variáveis (data/interim -> data/processed)")
    tabelas = features.construir()

    print("[4/4] Validação e documentação")
    dicionario.exportar(tabelas)
    validacao.gerar_relatorio(tabelas)
    print("Concluído.")


if __name__ == "__main__":
    main()
