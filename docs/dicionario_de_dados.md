# Dicionário de dados

Gerado automaticamente por `src/envelhecimento/dicionario.py` - não edite à mão.

Valores em reais estão a preços médios de **2023** (corrigidos pelo IPCA). Idoso = **60 anos ou mais**.

## `data/processed/painel_uf_ano.csv`

Tabela principal. Uma linha por UF e ano.  
**Cobertura:** 27 UFs x 2014-2023 - **270 linhas, 53 colunas.**

| Variável | Definição | Unidade | Fonte | Cálculo | Limitações |
|---|---|---|---|---|---|
| `cod_uf` | Código IBGE da unidade da federação | código (2 dígitos) | IBGE | - | - |
| `sigla_uf` | Sigla da UF | texto | IBGE | - | - |
| `nome_uf` | Nome da UF | texto | IBGE | - | - |
| `regiao` | Grande região | texto | IBGE | - | - |
| `ano` | Ano de referência | ano | - | - | No SIH é o ano de processamento; nas finanças, o exercício. |
| `pop_total` | População residente total | pessoas | IBGE, Projeções da População (Rev. 2024) | soma de todas as idades | Estimativa/projeção, não contagem. |
| `pop_0_14` | População de 0 a 14 anos | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 0-14 | - |
| `pop_15_59` | População de 15 a 59 anos (idade ativa, coerente com idoso = 60+) | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 15-59 | - |
| `pop_60_mais` | População de 60 anos ou mais (pessoas idosas) | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 60 a 90+ | - |
| `pop_65_mais` | População de 65 anos ou mais | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 65 a 90+ | Só para comparação internacional; o projeto usa 60+. |
| `pop_80_mais` | População de 80 anos ou mais | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 80 a 90+ | - |
| `pct_60_mais` | Participação de idosos (60+) na população | % | IBGE, Projeções da População (Rev. 2024) | 100 x pop_60_mais / pop_total | - |
| `pct_65_mais` | Participação de pessoas de 65+ na população | % | IBGE, Projeções da População (Rev. 2024) | 100 x pop_65_mais / pop_total | - |
| `pct_80_mais` | Participação de pessoas de 80+ na população | % | IBGE, Projeções da População (Rev. 2024) | 100 x pop_80_mais / pop_total | - |
| `razao_dep_idosos` | Razão de dependência de idosos | idosos por 100 pessoas de 15-59 | IBGE, Projeções da População (Rev. 2024) | 100 x pop_60_mais / pop_15_59 | Indicador demográfico: nem todo idoso é dependente, nem todo adulto trabalha. |
| `razao_dep_jovens` | Razão de dependência de jovens | crianças por 100 pessoas de 15-59 | IBGE, Projeções da População (Rev. 2024) | 100 x pop_0_14 / pop_15_59 | - |
| `razao_dep_total` | Razão de dependência total | dependentes por 100 pessoas de 15-59 | IBGE, Projeções da População (Rev. 2024) | razao_dep_idosos + razao_dep_jovens | - |
| `indice_envelhecimento` | Índice de envelhecimento | idosos por 100 crianças | IBGE, Projeções da População (Rev. 2024) | 100 x pop_60_mais / pop_0_14 | - |
| `internacoes_total` | Internações no SUS, todas as idades | internações | DATASUS, SIH/SUS (TABNET, por residência) | soma das faixas | Conta internações (AIH), não pessoas; só rede SUS; ano de processamento. |
| `internacoes_60_mais` | Internações de pessoas de 60+ | internações | DATASUS, SIH/SUS (TABNET, por residência) | soma das faixas 60-69, 70-79, 80+ | Conta internações (AIH), não pessoas; só rede SUS; ano de processamento. |
| `pct_internacoes_60_mais` | Parcela das internações que é de idosos | % | DATASUS, SIH/SUS (TABNET, por residência) | 100 x internacoes_60_mais / internacoes_total | - |
| `tx_internacao_total` | Taxa de internação geral | internações por 1.000 hab. | DATASUS SIH/SUS + IBGE Projeções | 1000 x internacoes_total / pop_total | Conta internações (AIH), não pessoas; só rede SUS; ano de processamento. |
| `tx_internacao_60_mais` | Taxa de internação de idosos | internações por 1.000 idosos | DATASUS SIH/SUS + IBGE Projeções | 1000 x internacoes_60_mais / pop_60_mais | Conta internações (AIH), não pessoas; só rede SUS; ano de processamento. |
| `tx_internacao_0_59` | Taxa de internação de não idosos | internações por 1.000 hab. de 0-59 | DATASUS SIH/SUS + IBGE Projeções | 1000 x internações 0-59 / população 0-59 | Conta internações (AIH), não pessoas; só rede SUS; ano de processamento. |
| `valor_sih_real` | Valor total aprovado das internações | R$ de 2023 | DATASUS, SIH/SUS (TABNET, por residência) | valor total deflacionado pelo IPCA para reais de 2023 | Valor aprovado na tabela SUS, não o custo real; não é o gasto total com saúde. |
| `valor_sih_60_mais_real` | Valor aprovado das internações de idosos | R$ de 2023 | DATASUS, SIH/SUS (TABNET, por residência) | deflacionado pelo IPCA para reais de 2023 | Valor aprovado na tabela SUS, não o custo real; não é o gasto total com saúde. |
| `pct_valor_sih_60_mais` | Parcela do valor das internações que é de idosos | % | DATASUS, SIH/SUS (TABNET, por residência) | 100 x valor_sih_60_mais_real / valor_sih_real | - |
| `valor_medio_internacao_60_mais_real` | Valor médio aprovado por internação de idoso | R$ de 2023 por internação | DATASUS, SIH/SUS (TABNET, por residência) | valor_sih_60_mais_real / internacoes_60_mais | Valor aprovado na tabela SUS, não o custo real; não é o gasto total com saúde. |
| `permanencia_media_60_mais` | Duração média da internação de idosos | dias | DATASUS, SIH/SUS (TABNET, por residência) | dias de permanência 60+ / internacoes_60_mais | - |
| `tx_mortalidade_hosp_60_mais` | Mortalidade hospitalar de idosos | % das internações | DATASUS, SIH/SUS (TABNET, por residência) | 100 x óbitos 60+ / internacoes_60_mais | - |
| `razao_tx_internacao_idoso_nao_idoso` | Quantas vezes o idoso interna mais que o não idoso | razão | DATASUS SIH/SUS + IBGE Projeções | tx_internacao_60_mais / tx_internacao_0_59 | - |
| `pib_real` | Produto Interno Bruto da UF | R$ de 2023 | IBGE, Contas Regionais (SIDRA 5938) | PIB a preços correntes deflacionado pelo IPCA para reais de 2023 | Deflacionado pelo IPCA (índice de preços ao consumidor), não pelo deflator do PIB de cada UF. |
| `receita_corrente_real` | Receita corrente do governo estadual, já sem as deduções (repasses aos municípios, FUNDEB) | R$ de 2023 | Tesouro, SICONFI (DCA) Anexo I-C | (receitas brutas - deduções) deflacionado pelo IPCA para reais de 2023 | Só o governo estadual. Não é a RCL oficial da LRF. |
| `desp_saude_real` | Despesa do governo estadual na função Saúde | R$ de 2023 | Tesouro, SICONFI (DCA) Anexo I-E | função 10, empenhada, deflacionado pelo IPCA para reais de 2023 | Só o governo estadual (não soma municípios nem União). Despesa empenhada. Não separa quanto foi gasto com idosos. |
| `desp_previdencia_estadual_real` | Despesa do governo estadual na função Previdência Social (servidores estaduais) | R$ de 2023 | Tesouro, SICONFI (DCA) Anexo I-E | função 09, empenhada, deflacionado pelo IPCA para reais de 2023 | É a previdência dos servidores do estado (RPPS), não o INSS. Série com quebras de classificação contábil (PR e AL em 2016, entre outros): não comparar ao longo do tempo. |
| `dependencia_transferencias_pct` | Dependência de transferências | % da receita corrente bruta | Tesouro, SICONFI (DCA) Anexo I-C | 100 x transferências correntes / receita corrente bruta | Inclui todas as transferências correntes (União, convênios etc.). |
| `divida_pct_rcl` | Dívida consolidada líquida sobre receita corrente líquida | % da RCL | Tesouro, SICONFI (RGF Anexo 02) | 100 x DCL / RCL, posição do 3º quadrimestre | Ausente em 2014 (RGF disponível na API a partir de 2015) e no AP em 2017 (linha ausente na fonte). Pode ser negativa. |
| `pib_pc_real` | PIB por habitante | R$ de 2023 por hab. | IBGE, Contas Regionais (SIDRA 5938) + IBGE Projeções | pib_real / pop_total | Deflacionado pelo IPCA (índice de preços ao consumidor), não pelo deflator do PIB de cada UF. |
| `receita_corrente_pc_real` | Receita corrente por habitante | R$ de 2023 por hab. | Tesouro, SICONFI (DCA) | receita_corrente_real / pop_total | Só o governo estadual. |
| `receita_tributaria_pc_real` | Receita de impostos, taxas e contribuições de melhoria por habitante (bruta) | R$ de 2023 por hab. | Tesouro, SICONFI (DCA) Anexo I-C | receita tributária bruta real / pop_total | Plano de contas mudou em 2018; contas casadas pelo código. |
| `desp_saude_pc_real` | Despesa estadual em saúde por habitante | R$ de 2023 por hab. | Tesouro, SICONFI (DCA) | desp_saude_real / pop_total | Só o governo estadual (não soma municípios nem União). Despesa empenhada. |
| `desp_saude_liquidada_pc_real` | Idem, usando a despesa liquidada (para análise de sensibilidade) | R$ de 2023 por hab. | Tesouro, SICONFI (DCA) | função 10 liquidada real / pop_total | Só o governo estadual. |
| `desp_saude_por_idoso_real` | Despesa estadual em saúde dividida pelo número de idosos | R$ de 2023 por idoso | Tesouro, SICONFI (DCA) | desp_saude_real / pop_60_mais | Indicador de alocação agregada: NÃO é o gasto com cada idoso. |
| `desp_saude_pct_receita` | Esforço em saúde: parcela da receita corrente gasta na função Saúde | % da receita corrente | Tesouro, SICONFI (DCA) | 100 x desp_saude_real / receita_corrente_real | Não é o percentual constitucional de ASPS (base de cálculo diferente). |
| `desp_saude_pct_pib` | Despesa estadual em saúde como parcela do PIB da UF | % do PIB | Tesouro, SICONFI (DCA) + IBGE, Contas Regionais (SIDRA 5938) | 100 x desp_saude_real / pib_real | Só o governo estadual (não soma municípios nem União). Despesa empenhada. |
| `desp_previdencia_estadual_pc_real` | Idem, por habitante | R$ de 2023 por hab. | Tesouro, SICONFI (DCA) | desp_previdencia_estadual_real / pop_total | Idem. |
| `desp_previdencia_estadual_pct_receita` | Peso da previdência estadual na receita corrente | % da receita corrente | Tesouro, SICONFI (DCA) | 100 x desp_previdencia_estadual_real / receita_corrente_real | Classificação por função varia entre estados; comparar com cautela. |
| `valor_sih_pc_real` | Valor aprovado de internações por habitante | R$ de 2023 por hab. | DATASUS SIH/SUS + IBGE Projeções | valor_sih_real / pop_total | Valor aprovado na tabela SUS, não o custo real; não é o gasto total com saúde. |
| `cresc_pib_real_pct` | Variação anual do PIB em reais constantes (poder de compra do PIB) | % ao ano | IBGE, Contas Regionais (SIDRA 5938) | 100 x (pib_real / pib_real do ano anterior - 1) | Deflacionado pelo IPCA (índice de preços ao consumidor), não pelo deflator do PIB de cada UF. NÃO é o crescimento em volume: em anos de alta de commodities (2020-2021) fica acima dele. |
| `cresc_pib_pc_real_pct` | Variação anual do PIB por habitante em reais constantes | % ao ano | IBGE, Contas Regionais (SIDRA 5938) | idem, com pib_pc_real | Deflacionado pelo IPCA (índice de preços ao consumidor), não pelo deflator do PIB de cada UF. Mesma ressalva de cresc_pib_real_pct. |
| `cresc_desp_saude_pc_real_pct` | Crescimento real da despesa em saúde por habitante | % ao ano | Tesouro, SICONFI (DCA) | variação sobre o ano anterior | Ausente em 2014 (não há 2013 na API). |
| `cresc_receita_corrente_pc_real_pct` | Crescimento real da receita corrente por habitante | % ao ano | Tesouro, SICONFI (DCA) | variação sobre o ano anterior | Ausente em 2014 (não há 2013 na API). |
| `var_pct_60_mais_pp` | Variação anual da participação de idosos | pontos percentuais | IBGE, Projeções da População (Rev. 2024) | pct_60_mais(ano) - pct_60_mais(ano-1) | - |

## `data/processed/perfil_uf.csv`

Uma linha por UF: média dos indicadores em 3 anos. Entrada do agrupamento.  
**Cobertura:** 27 UFs, média 2021-2023 - **27 linhas, 17 colunas.**

| Variável | Definição | Unidade | Fonte | Cálculo | Limitações |
|---|---|---|---|---|---|
| `cod_uf` | Código IBGE da unidade da federação | código (2 dígitos) | IBGE | - | - |
| `sigla_uf` | Sigla da UF | texto | IBGE | - | - |
| `nome_uf` | Nome da UF | texto | IBGE | - | - |
| `regiao` | Grande região | texto | IBGE | - | - |
| `periodo` | Anos usados na média do perfil estadual | texto | - | - | - |
| `pct_60_mais` | Participação de idosos (60+) na população | % | IBGE, Projeções da População (Rev. 2024) | 100 x pop_60_mais / pop_total | - |
| `razao_dep_idosos` | Razão de dependência de idosos | idosos por 100 pessoas de 15-59 | IBGE, Projeções da População (Rev. 2024) | 100 x pop_60_mais / pop_15_59 | Indicador demográfico: nem todo idoso é dependente, nem todo adulto trabalha. |
| `tx_internacao_60_mais` | Taxa de internação de idosos | internações por 1.000 idosos | DATASUS SIH/SUS + IBGE Projeções | 1000 x internacoes_60_mais / pop_60_mais | Conta internações (AIH), não pessoas; só rede SUS; ano de processamento. |
| `valor_medio_internacao_60_mais_real` | Valor médio aprovado por internação de idoso | R$ de 2023 por internação | DATASUS, SIH/SUS (TABNET, por residência) | valor_sih_60_mais_real / internacoes_60_mais | Valor aprovado na tabela SUS, não o custo real; não é o gasto total com saúde. |
| `desp_saude_pc_real` | Despesa estadual em saúde por habitante | R$ de 2023 por hab. | Tesouro, SICONFI (DCA) | desp_saude_real / pop_total | Só o governo estadual (não soma municípios nem União). Despesa empenhada. |
| `desp_saude_pct_receita` | Esforço em saúde: parcela da receita corrente gasta na função Saúde | % da receita corrente | Tesouro, SICONFI (DCA) | 100 x desp_saude_real / receita_corrente_real | Não é o percentual constitucional de ASPS (base de cálculo diferente). |
| `pib_pc_real` | PIB por habitante | R$ de 2023 por hab. | IBGE, Contas Regionais (SIDRA 5938) + IBGE Projeções | pib_real / pop_total | Deflacionado pelo IPCA (índice de preços ao consumidor), não pelo deflator do PIB de cada UF. |
| `receita_corrente_pc_real` | Receita corrente por habitante | R$ de 2023 por hab. | Tesouro, SICONFI (DCA) | receita_corrente_real / pop_total | Só o governo estadual. |
| `dependencia_transferencias_pct` | Dependência de transferências | % da receita corrente bruta | Tesouro, SICONFI (DCA) Anexo I-C | 100 x transferências correntes / receita corrente bruta | Inclui todas as transferências correntes (União, convênios etc.). |
| `divida_pct_rcl` | Dívida consolidada líquida sobre receita corrente líquida | % da RCL | Tesouro, SICONFI (RGF Anexo 02) | 100 x DCL / RCL, posição do 3º quadrimestre | Ausente em 2014 (RGF disponível na API a partir de 2015) e no AP em 2017 (linha ausente na fonte). Pode ser negativa. |
| `desp_previdencia_estadual_pct_receita` | Peso da previdência estadual na receita corrente | % da receita corrente | Tesouro, SICONFI (DCA) | 100 x desp_previdencia_estadual_real / receita_corrente_real | Classificação por função varia entre estados; comparar com cautela. |
| `pop_total` | População residente total | pessoas | IBGE, Projeções da População (Rev. 2024) | soma de todas as idades | Estimativa/projeção, não contagem. |

## `data/processed/demografia_uf_ano.csv`

Estrutura etária por UF e ano, incluindo as projeções.  
**Cobertura:** 27 UFs x 2000-2070 - **1,917 linhas, 20 colunas.**

| Variável | Definição | Unidade | Fonte | Cálculo | Limitações |
|---|---|---|---|---|---|
| `cod_uf` | Código IBGE da unidade da federação | código (2 dígitos) | IBGE | - | - |
| `sigla_uf` | Sigla da UF | texto | IBGE | - | - |
| `nome_uf` | Nome da UF | texto | IBGE | - | - |
| `regiao` | Grande região | texto | IBGE | - | - |
| `ano` | Ano de referência | ano | - | - | No SIH é o ano de processamento; nas finanças, o exercício. |
| `pop_total` | População residente total | pessoas | IBGE, Projeções da População (Rev. 2024) | soma de todas as idades | Estimativa/projeção, não contagem. |
| `pop_0_14` | População de 0 a 14 anos | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 0-14 | - |
| `pop_15_59` | População de 15 a 59 anos (idade ativa, coerente com idoso = 60+) | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 15-59 | - |
| `pop_15_64` | População de 15 a 64 anos (idade ativa no padrão internacional) | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 15-64 | - |
| `pop_60_mais` | População de 60 anos ou mais (pessoas idosas) | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 60 a 90+ | - |
| `pop_65_mais` | População de 65 anos ou mais | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 65 a 90+ | Só para comparação internacional; o projeto usa 60+. |
| `pop_80_mais` | População de 80 anos ou mais | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 80 a 90+ | - |
| `populacao_projetada` | Indica ano posterior ao Censo 2022 (população projetada, não estimada com base censitária) | verdadeiro/falso | IBGE, Projeções da População (Rev. 2024) | ano > 2022 | Toda a série é estimativa do IBGE; a marca separa o trecho que depende só de hipóteses. |
| `pct_60_mais` | Participação de idosos (60+) na população | % | IBGE, Projeções da População (Rev. 2024) | 100 x pop_60_mais / pop_total | - |
| `pct_65_mais` | Participação de pessoas de 65+ na população | % | IBGE, Projeções da População (Rev. 2024) | 100 x pop_65_mais / pop_total | - |
| `pct_80_mais` | Participação de pessoas de 80+ na população | % | IBGE, Projeções da População (Rev. 2024) | 100 x pop_80_mais / pop_total | - |
| `razao_dep_idosos` | Razão de dependência de idosos | idosos por 100 pessoas de 15-59 | IBGE, Projeções da População (Rev. 2024) | 100 x pop_60_mais / pop_15_59 | Indicador demográfico: nem todo idoso é dependente, nem todo adulto trabalha. |
| `razao_dep_jovens` | Razão de dependência de jovens | crianças por 100 pessoas de 15-59 | IBGE, Projeções da População (Rev. 2024) | 100 x pop_0_14 / pop_15_59 | - |
| `razao_dep_total` | Razão de dependência total | dependentes por 100 pessoas de 15-59 | IBGE, Projeções da População (Rev. 2024) | razao_dep_idosos + razao_dep_jovens | - |
| `indice_envelhecimento` | Índice de envelhecimento | idosos por 100 crianças | IBGE, Projeções da População (Rev. 2024) | 100 x pop_60_mais / pop_0_14 | - |

## `data/processed/demografia_brasil_ano.csv`

Estrutura etária do Brasil por ano, incluindo as projeções.  
**Cobertura:** Brasil x 2000-2070 - **71 linhas, 16 colunas.**

| Variável | Definição | Unidade | Fonte | Cálculo | Limitações |
|---|---|---|---|---|---|
| `ano` | Ano de referência | ano | - | - | No SIH é o ano de processamento; nas finanças, o exercício. |
| `pop_total` | População residente total | pessoas | IBGE, Projeções da População (Rev. 2024) | soma de todas as idades | Estimativa/projeção, não contagem. |
| `pop_0_14` | População de 0 a 14 anos | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 0-14 | - |
| `pop_15_59` | População de 15 a 59 anos (idade ativa, coerente com idoso = 60+) | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 15-59 | - |
| `pop_15_64` | População de 15 a 64 anos (idade ativa no padrão internacional) | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 15-64 | - |
| `pop_60_mais` | População de 60 anos ou mais (pessoas idosas) | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 60 a 90+ | - |
| `pop_65_mais` | População de 65 anos ou mais | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 65 a 90+ | Só para comparação internacional; o projeto usa 60+. |
| `pop_80_mais` | População de 80 anos ou mais | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 80 a 90+ | - |
| `populacao_projetada` | Indica ano posterior ao Censo 2022 (população projetada, não estimada com base censitária) | verdadeiro/falso | IBGE, Projeções da População (Rev. 2024) | ano > 2022 | Toda a série é estimativa do IBGE; a marca separa o trecho que depende só de hipóteses. |
| `pct_60_mais` | Participação de idosos (60+) na população | % | IBGE, Projeções da População (Rev. 2024) | 100 x pop_60_mais / pop_total | - |
| `pct_65_mais` | Participação de pessoas de 65+ na população | % | IBGE, Projeções da População (Rev. 2024) | 100 x pop_65_mais / pop_total | - |
| `pct_80_mais` | Participação de pessoas de 80+ na população | % | IBGE, Projeções da População (Rev. 2024) | 100 x pop_80_mais / pop_total | - |
| `razao_dep_idosos` | Razão de dependência de idosos | idosos por 100 pessoas de 15-59 | IBGE, Projeções da População (Rev. 2024) | 100 x pop_60_mais / pop_15_59 | Indicador demográfico: nem todo idoso é dependente, nem todo adulto trabalha. |
| `razao_dep_jovens` | Razão de dependência de jovens | crianças por 100 pessoas de 15-59 | IBGE, Projeções da População (Rev. 2024) | 100 x pop_0_14 / pop_15_59 | - |
| `razao_dep_total` | Razão de dependência total | dependentes por 100 pessoas de 15-59 | IBGE, Projeções da População (Rev. 2024) | razao_dep_idosos + razao_dep_jovens | - |
| `indice_envelhecimento` | Índice de envelhecimento | idosos por 100 crianças | IBGE, Projeções da População (Rev. 2024) | 100 x pop_60_mais / pop_0_14 | - |

## `data/processed/internacoes_uf_ano_faixa.csv`

Internações do SUS por UF de residência, ano e faixa etária.  
**Cobertura:** 27 UFs x 2008-2025 x 12 faixas - **5,832 linhas, 16 colunas.**

| Variável | Definição | Unidade | Fonte | Cálculo | Limitações |
|---|---|---|---|---|---|
| `cod_uf` | Código IBGE da unidade da federação | código (2 dígitos) | IBGE | - | - |
| `sigla_uf` | Sigla da UF | texto | IBGE | - | - |
| `nome_uf` | Nome da UF | texto | IBGE | - | - |
| `regiao` | Grande região | texto | IBGE | - | - |
| `ano` | Ano de referência | ano | - | - | No SIH é o ano de processamento; nas finanças, o exercício. |
| `faixa_etaria` | Faixa etária (padrão 'Faixa Etária 1' do TABNET) | texto | DATASUS, SIH/SUS (TABNET, por residência) | - | Faixas decenais a partir dos 20 anos. |
| `dias_permanencia` | Total de dias de internação | dias | DATASUS, SIH/SUS (TABNET, por residência) | soma | Conta internações (AIH), não pessoas; só rede SUS; ano de processamento. |
| `internacoes` | Internações hospitalares no SUS | internações | DATASUS, SIH/SUS (TABNET, por residência) | contagem de AIH aprovadas | Conta internações (AIH), não pessoas; só rede SUS; ano de processamento. |
| `obitos_hospitalares` | Internações que terminaram em óbito | óbitos | DATASUS, SIH/SUS (TABNET, por residência) | contagem | Óbitos durante a internação no SUS, não a mortalidade da população. |
| `populacao` | População residente na faixa etária | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades simples da faixa | Estimativa em 1º de julho. |
| `valor_sih_real` | Valor total aprovado das internações | R$ de 2023 | DATASUS, SIH/SUS (TABNET, por residência) | valor total deflacionado pelo IPCA para reais de 2023 | Valor aprovado na tabela SUS, não o custo real; não é o gasto total com saúde. |
| `tx_internacao` | Taxa de internação da faixa etária | internações por 1.000 hab. | DATASUS SIH/SUS + IBGE Projeções | 1000 x internacoes / populacao | Conta internações (AIH), não pessoas; só rede SUS; ano de processamento. |
| `valor_medio_internacao_real` | Valor médio aprovado por internação | R$ de 2023 por internação | DATASUS, SIH/SUS (TABNET, por residência) | valor_sih_real / internacoes | Valor aprovado na tabela SUS, não o custo real; não é o gasto total com saúde. |
| `permanencia_media` | Duração média da internação | dias | DATASUS, SIH/SUS (TABNET, por residência) | dias_permanencia / internacoes | - |
| `tx_mortalidade_hosp` | Taxa de mortalidade hospitalar | % das internações | DATASUS, SIH/SUS (TABNET, por residência) | 100 x obitos_hospitalares / internacoes | Depende do perfil dos casos atendidos. |
| `idoso` | Indica se a faixa etária é de 60 anos ou mais | verdadeiro/falso | - | faixa em {60-69, 70-79, 80+} | - |

## `data/processed/previdencia_brasil_ano.csv`

Contas do RGPS e contexto demográfico. Série NACIONAL (não existe por UF).  
**Cobertura:** Brasil x 1997-2025 - **29 linhas, 21 colunas.**

| Variável | Definição | Unidade | Fonte | Cálculo | Limitações |
|---|---|---|---|---|---|
| `ano` | Ano de referência | ano | - | - | No SIH é o ano de processamento; nas finanças, o exercício. |
| `rgps_arrecadacao_real` | Arrecadação líquida para o RGPS (INSS) | R$ de 2023 | Tesouro, Resultado do Tesouro Nacional | soma dos 12 meses, cada um corrigido pelo IPCA do mês | Série nacional. Regras e desonerações mudam ao longo do tempo. |
| `rgps_beneficios_real` | Benefícios previdenciários pagos pelo RGPS | R$ de 2023 | Tesouro, Resultado do Tesouro Nacional | idem | Inclui aposentadorias, pensões e auxílios; não inclui BPC. |
| `rgps_resultado_real` | Resultado do RGPS (negativo = déficit) | R$ de 2023 | Tesouro, Resultado do Tesouro Nacional | arrecadação - benefícios | Conceito de caixa do Tesouro. |
| `bpc_loas_real` | Benefício de Prestação Continuada (idosos de baixa renda e pessoas com deficiência) e RMV | R$ de 2023 | Tesouro, Resultado do Tesouro Nacional | soma dos 12 meses corrigidos | É assistência social, não previdência; inclui pessoas com deficiência de qualquer idade. |
| `pib_brasil_nominal` | PIB do Brasil a preços correntes | R$ correntes | Banco Central, SGS 1207 | - | Usado só como denominador das razões % do PIB. |
| `rgps_arrecadacao_pct_pib` | Arrecadação do RGPS como parcela do PIB | % do PIB | Tesouro, Resultado do Tesouro Nacional + BCB | 100 x valor nominal / PIB nominal | - |
| `rgps_beneficios_pct_pib` | Benefícios do RGPS como parcela do PIB | % do PIB | Tesouro, Resultado do Tesouro Nacional + BCB | idem | - |
| `rgps_resultado_pct_pib` | Resultado do RGPS como parcela do PIB | % do PIB | Tesouro, Resultado do Tesouro Nacional + BCB | idem | - |
| `bpc_loas_pct_pib` | BPC/RMV como parcela do PIB | % do PIB | Tesouro, Resultado do Tesouro Nacional + BCB | idem | - |
| `rgps_cobertura_pct` | Quanto da despesa com benefícios é coberto pela arrecadação | % | Tesouro, Resultado do Tesouro Nacional | 100 x arrecadação / benefícios | - |
| `pop_total` | População residente total | pessoas | IBGE, Projeções da População (Rev. 2024) | soma de todas as idades | Estimativa/projeção, não contagem. |
| `pop_15_59` | População de 15 a 59 anos (idade ativa, coerente com idoso = 60+) | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 15-59 | - |
| `pop_60_mais` | População de 60 anos ou mais (pessoas idosas) | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 60 a 90+ | - |
| `pct_60_mais` | Participação de idosos (60+) na população | % | IBGE, Projeções da População (Rev. 2024) | 100 x pop_60_mais / pop_total | - |
| `razao_dep_idosos` | Razão de dependência de idosos | idosos por 100 pessoas de 15-59 | IBGE, Projeções da População (Rev. 2024) | 100 x pop_60_mais / pop_15_59 | Indicador demográfico: nem todo idoso é dependente, nem todo adulto trabalha. |
| `rgps_beneficios_real_por_idoso` | Benefícios do RGPS divididos pela população de 60+ | R$ de 2023 por idoso | Tesouro, Resultado do Tesouro Nacional + IBGE | rgps_beneficios_real / pop_60_mais | Indicador agregado: nem todo benefício vai para idosos e nem todo idoso recebe. |
| `cresc_rgps_arrecadacao_real_pct` | Crescimento real da arrecadação do RGPS | % ao ano | Tesouro, Resultado do Tesouro Nacional | variação sobre o ano anterior | - |
| `cresc_rgps_beneficios_real_pct` | Crescimento real dos benefícios do RGPS | % ao ano | Tesouro, Resultado do Tesouro Nacional | variação sobre o ano anterior | - |
| `pos_reforma_2019` | Ano posterior à Reforma da Previdência (EC 103/2019) | verdadeiro/falso | - | ano >= 2020 | Marcador de contexto; os efeitos da reforma são graduais. |
| `pandemia` | Ano de pandemia de COVID-19 | verdadeiro/falso | - | ano em {2020, 2021} | Marcador de contexto. |

## `data/processed/gasto_sus_uf_ano_faixa.csv`

Valor pago pelo SUS por UF de residência, ano e faixa etária: internações e ambulatório identificado.  
**Cobertura:** 27 UFs x 2014-2025 x 12 faixas - **3,888 linhas, 13 colunas.**

| Variável | Definição | Unidade | Fonte | Cálculo | Limitações |
|---|---|---|---|---|---|
| `cod_uf` | Código IBGE da unidade da federação | código (2 dígitos) | IBGE | - | - |
| `sigla_uf` | Sigla da UF | texto | IBGE | - | - |
| `nome_uf` | Nome da UF | texto | IBGE | - | - |
| `regiao` | Grande região | texto | IBGE | - | - |
| `ano` | Ano de referência | ano | - | - | No SIH é o ano de processamento; nas finanças, o exercício. |
| `faixa_etaria` | Faixa etária (padrão 'Faixa Etária 1' do TABNET) | texto | DATASUS, SIH/SUS (TABNET, por residência) | - | Faixas decenais a partir dos 20 anos. |
| `populacao` | População residente na faixa etária | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades simples da faixa | Estimativa em 1º de julho. |
| `valor_sih_real` | Valor total aprovado das internações | R$ de 2023 | DATASUS, SIH/SUS (TABNET, por residência) | valor total deflacionado pelo IPCA para reais de 2023 | Valor aprovado na tabela SUS, não o custo real; não é o gasto total com saúde. |
| `valor_sia_real` | Valor aprovado da produção ambulatorial do SUS com paciente identificado | R$ de 2023 | DATASUS, SIA/SUS (TABNET, por residência) | valor aprovado deflacionado pelo IPCA para reais de 2023 | Ambulatório: só registros com paciente identificado (APAC e BPA-I); o boletim consolidado fica de fora. |
| `valor_sus_real` | Valor pago pelo SUS: internações mais ambulatório identificado | R$ de 2023 | DATASUS, SIH/SUS (TABNET, por residência) + SIA/SUS | valor_sih_real + valor_sia_real | Ambulatório: só registros com paciente identificado (APAC e BPA-I); o boletim consolidado fica de fora. Valor aprovado na tabela SUS, não o custo real; não é o gasto total com saúde. |
| `valor_sus_pc_real` | Valor pago pelo SUS por habitante da faixa etária | R$ de 2023 por hab. da faixa | DATASUS, SIH/SUS (TABNET, por residência) + SIA/SUS + IBGE | valor_sus_real / populacao | Ambulatório: só registros com paciente identificado (APAC e BPA-I); o boletim consolidado fica de fora. Não é o gasto total em saúde por pessoa. |
| `pct_valor_sus` | Parcela do valor pago pelo SUS na UF e no ano que coube à faixa etária | % | DATASUS, SIH/SUS (TABNET, por residência) + SIA/SUS | 100 x valor_sus_real / soma das faixas | Ambulatório: só registros com paciente identificado (APAC e BPA-I); o boletim consolidado fica de fora. |
| `idoso` | Indica se a faixa etária é de 60 anos ou mais | verdadeiro/falso | - | faixa em {60-69, 70-79, 80+} | - |

## `data/processed/cobertura_sia_ano.csv`

Quanto do valor ambulatorial do SUS tem UF e idade conhecidas, ano a ano.  
**Cobertura:** Brasil x 2014-2025 - **12 linhas, 4 colunas.**

| Variável | Definição | Unidade | Fonte | Cálculo | Limitações |
|---|---|---|---|---|---|
| `ano` | Ano de referência | ano | - | - | No SIH é o ano de processamento; nas finanças, o exercício. |
| `valor_sia_total_real` | Valor ambulatorial total do SUS no país, com ou sem paciente identificado | R$ de 2023 | DATASUS, SIA/SUS (TABNET, por residência) | soma de todas as linhas e colunas, deflacionado pelo IPCA para reais de 2023 | Inclui o boletim consolidado (BPA-C), sem idade nem residência. |
| `valor_sia_identificado_real` | Valor ambulatorial com UF de residência e idade conhecidas | R$ de 2023 | DATASUS, SIA/SUS (TABNET, por residência) | soma das 27 UFs e das faixas com idade, deflacionado pelo IPCA para reais de 2023 | É a parte que entra na análise por idade. |
| `pct_sia_identificado` | Cobertura: parcela do valor ambulatorial que tem UF e idade | % | DATASUS, SIA/SUS (TABNET, por residência) | 100 x identificado / total | Varia entre anos; conferir antes de comparar períodos. |

## `data/processed/saude_subfuncao_uf_ano.csv`

Composição da despesa estadual em saúde por subfunção.  
**Cobertura:** 27 UFs x 2014-2025 x até 7 subfunções - **1,939 linhas, 9 colunas.**

| Variável | Definição | Unidade | Fonte | Cálculo | Limitações |
|---|---|---|---|---|---|
| `cod_uf` | Código IBGE da unidade da federação | código (2 dígitos) | IBGE | - | - |
| `sigla_uf` | Sigla da UF | texto | IBGE | - | - |
| `nome_uf` | Nome da UF | texto | IBGE | - | - |
| `regiao` | Grande região | texto | IBGE | - | - |
| `ano` | Ano de referência | ano | - | - | No SIH é o ano de processamento; nas finanças, o exercício. |
| `subfuncao` | Subfunção da despesa em saúde (grupo de contas da função 10) | texto | Tesouro, SICONFI (DCA) Anexo I-E | agrupamento das contas 10.xxx | A classificação por subfunção varia entre estados (alguns lançam a folha em Administração geral) e mudou em 2018. |
| `desp_subfuncao_real` | Despesa do governo estadual na subfunção | R$ de 2023 | Tesouro, SICONFI (DCA) Anexo I-E | despesa empenhada deflacionado pelo IPCA para reais de 2023 | Só o governo estadual (não soma municípios nem União). Despesa empenhada. A classificação por subfunção varia entre estados (alguns lançam a folha em Administração geral) e mudou em 2018. |
| `desp_subfuncao_pc_real` | Despesa na subfunção por habitante | R$ de 2023 por hab. | Tesouro, SICONFI (DCA) | desp_subfuncao_real / pop_total | A classificação por subfunção varia entre estados (alguns lançam a folha em Administração geral) e mudou em 2018. |
| `pct_desp_saude` | Parcela da despesa estadual em saúde que foi para a subfunção | % da função Saúde | Tesouro, SICONFI (DCA) | 100 x desp_subfuncao_real / soma das subfunções | A classificação por subfunção varia entre estados (alguns lançam a folha em Administração geral) e mudou em 2018. |

## `data/processed/cenario_demografico_uf_ano.csv`

Cenário 'só demografia': internações e valor pago pelo SUS se as taxas de 2023 se mantivessem e só a população mudasse.  
**Cobertura:** 27 UFs x 2023-2060 - **1,026 linhas, 12 colunas.**

| Variável | Definição | Unidade | Fonte | Cálculo | Limitações |
|---|---|---|---|---|---|
| `cod_uf` | Código IBGE da unidade da federação | código (2 dígitos) | IBGE | - | - |
| `sigla_uf` | Sigla da UF | texto | IBGE | - | - |
| `nome_uf` | Nome da UF | texto | IBGE | - | - |
| `regiao` | Grande região | texto | IBGE | - | - |
| `ano` | Ano de referência | ano | - | - | No SIH é o ano de processamento; nas finanças, o exercício. |
| `pop_total` | População residente total | pessoas | IBGE, Projeções da População (Rev. 2024) | soma de todas as idades | Estimativa/projeção, não contagem. |
| `pop_15_59` | População de 15 a 59 anos (idade ativa, coerente com idoso = 60+) | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 15-59 | - |
| `pop_60_mais` | População de 60 anos ou mais (pessoas idosas) | pessoas | IBGE, Projeções da População (Rev. 2024) | soma das idades 60 a 90+ | - |
| `internacoes_cenario` | Internações no cenário em que cada faixa etária mantém a taxa de 2023 | internações | DATASUS SIH/SUS + IBGE Projeções | taxa de internação de 2023 por UF e faixa x população projetada | Cenário, não previsão: só a população muda; taxas, preços, tecnologia e oferta de serviços ficam fixos. |
| `internacoes_60_mais_cenario` | Idem, só pessoas de 60+ | internações | DATASUS SIH/SUS + IBGE Projeções | soma das faixas 60-69, 70-79 e 80+ | Cenário, não previsão: só a população muda; taxas, preços, tecnologia e oferta de serviços ficam fixos. |
| `valor_sus_cenario_real` | Valor pago pelo SUS no cenário em que cada faixa etária mantém o valor por pessoa de 2023 | R$ de 2023 | DATASUS, SIH/SUS (TABNET, por residência) + SIA/SUS + IBGE | valor por pessoa de 2023 por UF e faixa x população projetada | Cenário, não previsão: só a população muda; taxas, preços, tecnologia e oferta de serviços ficam fixos. Ambulatório: só registros com paciente identificado (APAC e BPA-I); o boletim consolidado fica de fora. |
| `valor_sus_60_mais_cenario_real` | Idem, só pessoas de 60+ | R$ de 2023 | DATASUS, SIH/SUS (TABNET, por residência) + SIA/SUS + IBGE | soma das faixas 60-69, 70-79 e 80+ | Cenário, não previsão: só a população muda; taxas, preços, tecnologia e oferta de serviços ficam fixos. |
