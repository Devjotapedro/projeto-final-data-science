# Relatório de qualidade dos dados

Gerado automaticamente por `src/envelhecimento/validacao.py` a cada execução do pipeline - não edite à mão.
O relatório **aponta** problemas; ele não corrige nem remove nada.

## 1. De onde vieram os arquivos brutos

| fonte | arquivos | megabytes | baixado_em |
|---|---|---|---|
| Banco Central - SGS 1207 (PIB anual do Brasil, R$ correntes) | 1 | 0.00 | 2026-12-01 02:10 |
| IBGE - API de malhas geográficas | 1 | 0.10 | 2026-12-01 02:10 |
| IBGE - Projeções da População (Revisão 2024) | 1 | 4.61 | 2026-12-01 02:10 |
| IBGE - SIDRA tabela 1737 (IPCA, número-índice, dez/1993 = 100) | 1 | 0.17 | 2026-12-01 02:10 |
| IBGE - SIDRA tabela 5938 (PIB a preços correntes por UF) | 1 | 0.17 | 2026-12-01 02:10 |
| Ministério da Saúde - DATASUS, SIA/SUS (TABNET, produção ambulatorial por local de residência) | 27 | 0.29 | 2026-12-07 01:46 |
| Ministério da Saúde - DATASUS, SIH/SUS (TABNET, morbidade hospitalar por local de residência) | 72 | 0.43 | 2026-12-01 03:11 |
| Tesouro Nacional - Resultado do Tesouro Nacional (série histórica) | 1 | 4.34 | 2026-12-01 03:11 |
| Tesouro Nacional - SICONFI (API de dados abertos) | 35 | 3.99 | 2026-12-01 02:54 |

Detalhe arquivo a arquivo (endereço, data e SHA-256): `data/raw/MANIFESTO.csv`.

## 2. Tabelas limpas por fonte: tamanho, cobertura e chaves

| tabela | linhas | UFs | anos | chave | duplicatas_na_chave |
|---|---|---|---|---|---|
| fiscal_uf_ano.csv | 324 | 27 | 2014-2025 | cod_uf + ano | 0 |
| ipca_anual.csv | 46 | Brasil | 1980-2025 | ano | 0 |
| ipca_mensal.csv | 563 | Brasil | 1979-2026 | ano + mes | 0 |
| pib_brasil_ano.csv | 63 | Brasil | 1963-2025 | ano | 0 |
| pib_uf_ano.csv | 594 | 27 | 2002-2023 | cod_uf + ano | 0 |
| populacao_brasil_ano.csv | 71 | Brasil | 2000-2070 | ano | 0 |
| populacao_uf_ano.csv | 1917 | 27 | 2000-2070 | cod_uf + ano | 0 |
| populacao_uf_ano_faixa.csv | 23004 | 27 | 2000-2070 | cod_uf + ano + faixa_etaria | 0 |
| rgps_mensal.csv | 358 | Brasil | 1997-2026 | ano + mes | 0 |
| saude_subfuncao_uf_ano.csv | 1939 | 27 | 2014-2025 | cod_uf + ano | 1615 |
| sia_cobertura_ano.csv | 12 | Brasil | 2014-2025 | ano | 0 |
| sia_medicamentos_uf_ano_faixa.csv | 972 | 27 | 2021-2023 | cod_uf + ano + faixa_etaria | 0 |
| sia_uf_ano_faixa.csv | 3888 | 27 | 2014-2025 | cod_uf + ano + faixa_etaria | 0 |
| sih_uf_ano_faixa.csv | 5832 | 27 | 2008-2025 | cod_uf + ano + faixa_etaria | 0 |

## 3. Cobertura no recorte do painel (2014-2023)

UF-ano que faltam em cada fonte (o que desapareceria em um *inner join*):

| fonte | UF-ano esperados | presentes | faltantes |
|---|---|---|---|
| populacao_uf_ano.csv | 270 | 270 | - |
| sih_uf_ano_faixa.csv | 270 | 270 | - |
| pib_uf_ano.csv | 270 | 270 | - |
| fiscal_uf_ano.csv | 270 | 270 | - |

## 4. Valores ausentes no painel

| variavel | ausentes | pct | onde |
|---|---|---|---|
| divida_pct_rcl | 28 | 10.37 | todas as UFs em 2014; AP/2017 |
| cresc_desp_saude_pc_real_pct | 27 | 10.00 | todas as UFs em 2014 |
| cresc_receita_corrente_pc_real_pct | 27 | 10.00 | todas as UFs em 2014 |

## 5. Checagens de consistência

| checagem | resultado |
|---|---|
| Soma do PIB das 27 UFs (IBGE) x PIB do Brasil (Banco Central) | diferença máxima de 0.000% (2002-2023) |
| Soma da população das 27 UFs x total Brasil (mesma fonte) | diferença máxima de 0.00000% |
| `pct_60_mais` dentro de [0, 40] | ok |
| `tx_internacao_60_mais` dentro de [20, 400] | ok |
| `desp_saude_pct_receita` dentro de [0, 40] | ok |
| `dependencia_transferencias_pct` dentro de [0, 100] | ok |
| `permanencia_media_60_mais` dentro de [2, 15] | ok |
| Painel balanceado (27 UFs em todos os anos, chave única) | ok |

## 6. Valores extremos (comparação entre UFs dentro do mesmo ano)

Critério: escore z robusto (mediana e MAD) acima de 3,5 em módulo. **Extremo não é sinônimo de erro**: o Distrito Federal, por exemplo, é extremo em quase tudo por ser uma UF-cidade. Investigar antes de decidir.

| variavel | UF | anos | valor_medio | mediana_das_UFs | z_robusto_max |
|---|---|---|---|---|---|
| desp_previdencia_estadual_pct_receita | RN | 2021 | 33.32 | 16.69 | 3.85 |
| desp_previdencia_estadual_pct_receita | RS | 2021 | 32.09 | 16.69 | 3.57 |
| desp_saude_pc_real | AC | 2014-2023 (4 anos) | 1,604.41 | 677.35 | 5.26 |
| desp_saude_pc_real | AP | 2014-2023 (5 anos) | 1,775.15 | 728.21 | 5.61 |
| desp_saude_pc_real | DF | 2014-2021 (6 anos) | 2,272.01 | 673.46 | 15.10 |
| desp_saude_pc_real | RR | 2015-2023 (8 anos) | 1,773.74 | 710.64 | 5.29 |
| desp_saude_pc_real | TO | 2014-2023 (4 anos) | 1,591.43 | 676.99 | 4.80 |
| divida_pct_rcl | MG | 2016-2023 (8 anos) | 181.62 | 40.98 | 6.97 |
| divida_pct_rcl | RJ | 2016-2023 (8 anos) | 240.37 | 40.98 | 10.01 |
| divida_pct_rcl | RS | 2015-2023 (9 anos) | 210.54 | 43.02 | 7.41 |
| divida_pct_rcl | SP | 2016-2023 (7 anos) | 158.45 | 42.36 | 5.75 |
| permanencia_media_60_mais | RJ | 2014-2017 (3 anos) | 11.52 | 6.70 | 3.70 |
| permanencia_media_60_mais | RR | 2022-2023 (2 anos) | 10.35 | 6.50 | 4.66 |
| pib_pc_real | DF | 2014-2023 (10 anos) | 117,808.24 | 33,294.59 | 7.30 |
| receita_corrente_pc_real | AC | 2023 | 10,899.18 | 5,467.08 | 3.78 |
| receita_corrente_pc_real | AP | 2022-2023 (2 anos) | 11,415.67 | 5,472.04 | 4.34 |
| receita_corrente_pc_real | DF | 2015-2023 (4 anos) | 11,922.94 | 4,848.01 | 6.08 |
| receita_corrente_pc_real | RR | 2016 | 9,469.02 | 4,543.68 | 3.57 |

## 7. Saltos de um ano para o outro (acima de 40%)

Candidatos a erro de registro ou mudança de classificação contábil. Conferir na fonte antes de usar.

| variavel | UF | ano | valor | variacao_pct |
|---|---|---|---|---|
| desp_saude_pc_real | AP | 2020 | 1,836.22 | 42.64 |
| desp_saude_pc_real | MT | 2017 | 638.04 | 56.89 |
| desp_saude_pc_real | DF | 2015 | 3,677.63 | 79.18 |
| desp_saude_pc_real | DF | 2017 | 1,667.10 | -40.11 |
| desp_previdencia_estadual_pc_real | RR | 2021 | 272.83 | 41.84 |
| desp_previdencia_estadual_pc_real | AP | 2016 | 180.76 | 44.15 |
| desp_previdencia_estadual_pc_real | AP | 2019 | 438.79 | 85.72 |
| desp_previdencia_estadual_pc_real | AP | 2022 | 583.98 | 40.13 |
| desp_previdencia_estadual_pc_real | PI | 2019 | 1,123.85 | 59.53 |
| desp_previdencia_estadual_pc_real | AL | 2015 | 340.54 | 45.69 |
| desp_previdencia_estadual_pc_real | AL | 2016 | 743.48 | 118.33 |
| desp_previdencia_estadual_pc_real | RJ | 2017 | 1,895.08 | 42.09 |
| desp_previdencia_estadual_pc_real | PR | 2016 | 1,552.68 | 286.92 |
| desp_previdencia_estadual_pc_real | GO | 2020 | 981.50 | 61.39 |
| desp_previdencia_estadual_pc_real | DF | 2015 | 2,528.60 | 153.18 |
| desp_previdencia_estadual_pc_real | DF | 2017 | 1,284.11 | -41.47 |
| desp_previdencia_estadual_pc_real | DF | 2018 | 1,955.21 | 52.26 |
| tx_internacao_60_mais | AP | 2023 | 159.81 | 87.20 |
