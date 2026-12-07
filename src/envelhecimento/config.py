"""Configurações centrais: caminhos, recorte temporal e tabela de UFs.

Tudo o que é "decisão de projeto" e pode mudar fica aqui, em um único lugar.
"""
from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------- caminhos
RAIZ = Path(__file__).resolve().parents[2]
DADOS = RAIZ / "data"
BRUTO = DADOS / "raw"              # arquivos originais, exatamente como vieram da fonte
INTERMEDIARIO = DADOS / "interim"  # uma tabela limpa por fonte
PROCESSADO = DADOS / "processed"   # tabelas finais, prontas para análise
DOCS = RAIZ / "docs"
FIGURAS = RAIZ / "figures"
MANIFESTO = BRUTO / "MANIFESTO.csv"

# ---------------------------------------------------------------- recorte
# Painel principal UF x ano. Limites definidos pela interseção das fontes:
#   - SICONFI/DCA (despesa por função e receitas dos estados): a partir de 2014
#   - IBGE/Contas Regionais (PIB por UF): até 2023
PAINEL_INICIO = 2014
PAINEL_FIM = 2023

# Anos pedidos a cada fonte (mais largos que o painel: sobram para contexto).
SIH_ANOS = range(2008, 2026)       # SIH/SUS por local de residência começa em 2008
SIA_ANOS = range(2014, 2026)       # SIA/SUS: do início do painel em diante (anos antigos travam no TABNET)
SICONFI_ANOS = range(2014, 2026)   # DCA disponível na API a partir de 2014
RGF_ANOS = range(2015, 2026)       # RGF disponível na API a partir de 2015

# Todos os valores em reais são convertidos para preços médios deste ano (IPCA).
ANO_BASE_PRECOS = 2023

# Definição de "idoso": 60 anos ou mais (Estatuto da Pessoa Idosa, Lei 10.741/2003).
# É também o único corte que o SIH/SUS (TABNET) permite: lá as faixas são decenais
# (60-69, 70-79, 80+), então 65+ não pode ser calculado para internações.
IDADE_IDOSO = 60
# Último ano com base censitária na Revisão 2024 das projeções do IBGE (Censo 2022).
ULTIMO_ANO_BASE_CENSITARIA = 2022

# Janela usada na tabela de perfis estaduais (média de 3 anos reduz ruído anual).
PERFIL_ANOS = (2021, 2022, 2023)

# ---------------------------------------------------------------- UFs
_UFS = [
    (11, "RO", "Rondônia", "Norte"), (12, "AC", "Acre", "Norte"),
    (13, "AM", "Amazonas", "Norte"), (14, "RR", "Roraima", "Norte"),
    (15, "PA", "Pará", "Norte"), (16, "AP", "Amapá", "Norte"),
    (17, "TO", "Tocantins", "Norte"),
    (21, "MA", "Maranhão", "Nordeste"), (22, "PI", "Piauí", "Nordeste"),
    (23, "CE", "Ceará", "Nordeste"), (24, "RN", "Rio Grande do Norte", "Nordeste"),
    (25, "PB", "Paraíba", "Nordeste"), (26, "PE", "Pernambuco", "Nordeste"),
    (27, "AL", "Alagoas", "Nordeste"), (28, "SE", "Sergipe", "Nordeste"),
    (29, "BA", "Bahia", "Nordeste"),
    (31, "MG", "Minas Gerais", "Sudeste"), (32, "ES", "Espírito Santo", "Sudeste"),
    (33, "RJ", "Rio de Janeiro", "Sudeste"), (35, "SP", "São Paulo", "Sudeste"),
    (41, "PR", "Paraná", "Sul"), (42, "SC", "Santa Catarina", "Sul"),
    (43, "RS", "Rio Grande do Sul", "Sul"),
    (50, "MS", "Mato Grosso do Sul", "Centro-Oeste"), (51, "MT", "Mato Grosso", "Centro-Oeste"),
    (52, "GO", "Goiás", "Centro-Oeste"), (53, "DF", "Distrito Federal", "Centro-Oeste"),
]
UFS = pd.DataFrame(_UFS, columns=["cod_uf", "sigla_uf", "nome_uf", "regiao"])
CODIGOS_UF = UFS["cod_uf"].tolist()

# Faixas etárias do SIH/SUS ("Faixa Etária 1" do TABNET):
# rótulo original -> (rótulo padronizado, idade mínima, idade máxima)
FAIXAS_SIH = {
    "Menor 1 ano": ("00", 0, 0),
    "1 a 4 anos": ("01-04", 1, 4),
    "5 a 9 anos": ("05-09", 5, 9),
    "10 a 14 anos": ("10-14", 10, 14),
    "15 a 19 anos": ("15-19", 15, 19),
    "20 a 29 anos": ("20-29", 20, 29),
    "30 a 39 anos": ("30-39", 30, 39),
    "40 a 49 anos": ("40-49", 40, 49),
    "50 a 59 anos": ("50-59", 50, 59),
    "60 a 69 anos": ("60-69", 60, 69),
    "70 a 79 anos": ("70-79", 70, 79),
    "80 anos e mais": ("80+", 80, 200),
}
FAIXAS_IDOSO = ["60-69", "70-79", "80+"]


def garantir_pastas() -> None:
    for p in (BRUTO, INTERMEDIARIO, PROCESSADO, DOCS, FIGURAS):
        p.mkdir(parents=True, exist_ok=True)
