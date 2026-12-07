# O Brasil está preparado para envelhecer?

**Como o envelhecimento populacional afeta, e afetará, os gastos em saúde no Brasil**

Projeto integrador da disciplina **IMD1151 – Ciência de Dados** (IMD/UFRN), 3ª unidade.
Prof. Dr. André Fonseca · Apresentação: 7 de dezembro de 2026

| Integrante | Frente principal |
|---|---|
| João Pedro | Arquitetura do projeto, coleta e preparação dos dados; demografia; revisão final |
| Lucas | Saúde (internações e gasto por idade); inferência estatística |
| Danilo | Tabelas de gasto por faixa etária e cenário demográfico; agrupamento dos estados |

**Para ver os resultados de uma vez:** abra a apresentação final, [`slides/apresentacao_final.pdf`](slides/apresentacao_final.pdf).

---

## 1. Pergunta e trilha

**Pergunta central.** Como o envelhecimento populacional afeta, e afetará, os gastos em saúde no Brasil?

| # | Pergunta | Como é investigada | Onde |
|---|---|---|---|
| 1 | O Brasil está envelhecendo, e de forma igual entre os estados? | descrição | notebook 02, seção 1 |
| 2 | Os idosos usam mais o hospital? | descrição | notebook 02, seção 2 |
| 3 | Quanto mais o SUS gasta com um idoso? | descrição e teste pareado | notebooks 02 (seção 3) e 03 (seção 4) |
| 4 | O crescimento vem de haver mais idosos ou de cada idoso usar mais? | decomposição e teste pareado | notebooks 02 (seção 2.2) e 03 (seção 4) |
| 5 | Estados mais envelhecidos gastam mais em saúde? | **inferência (pergunta principal)** | notebook 03, seções 1 a 3 |
| 6 | E daqui para a frente? | cenário demográfico | notebook 02, seção 5 |
| 7 | Há perfis diferentes de estados? | agrupamento exploratório | notebook 04 |

**Trilha escolhida: A – Inferência estatística.**
Pergunta inferencial principal: *entre as unidades da federação, a participação de idosos na população está associada à despesa estadual em saúde por habitante?* (correlação de Spearman, teste de permutação e intervalo de confiança por *bootstrap*, com nível de 5% fixado antes da leitura dos resultados; decisão D22).

> O projeto estuda **associações** em dados observacionais agregados por estado. Ele não permite afirmar que o envelhecimento *causa* aumento de gasto.

**Mudança de escopo.** A proposta original incluía previdência e capacidade fiscal dos estados. Concentramos o trabalho na saúde porque só nela foi possível medir o gasto **por faixa etária**. A mudança e seus motivos estão registrados na decisão D25 de [`docs/decisoes.md`](docs/decisoes.md).

## 2. Situação atual

| Etapa (documentação da análise) | Onde está | Situação |
|---|---|---|
| 1 · Problema | este README | ✅ |
| 2 · Dados | [`data/README.md`](data/README.md), [`docs/dicionario_de_dados.md`](docs/dicionario_de_dados.md) | ✅ |
| 3 · Preparação | [`notebooks/01_dados_e_preparacao.ipynb`](notebooks/01_dados_e_preparacao.ipynb), [`docs/decisoes.md`](docs/decisoes.md), [`docs/relatorio_qualidade.md`](docs/relatorio_qualidade.md) | ✅ |
| 4 · Exploração | [`notebooks/02_exploracao.ipynb`](notebooks/02_exploracao.ipynb) | ✅ |
| 5 · Método · 6 · Resultados | [`notebooks/03_inferencia.ipynb`](notebooks/03_inferencia.ipynb) | ✅ |
| (complementar) Agrupamento | [`notebooks/04_agrupamento.ipynb`](notebooks/04_agrupamento.ipynb) | ✅ escopo aprovado pelo professor |
| 7 · Limitações | seção 8 | ✅ |
| 8 · Conclusão · 9 · Contribuições | seções 7 e 9 | ✅ |
| Apresentação | [`slides/apresentacao_final.pdf`](slides/apresentacao_final.pdf) | ✅ |

## 3. Dados

Unidade de observação principal: **uma UF, em um ano, em uma faixa etária** (27 UFs × 2014–2025 × 12 faixas = 3.888 observações).
Para comparar estados: **uma UF**, na média de 2021–2023 (27 observações).
Todas as fontes são oficiais e públicas, e foram coletadas por código.

| Dimensão | Fonte | O que fornece |
|---|---|---|
| Demografia | IBGE – Projeções da População (Revisão 2024) | população por idade, UF e ano, 2000–2070 |
| Internações | DATASUS – SIH/SUS, por local de residência | internações, valor aprovado, permanência e óbitos por faixa etária, 2008–2025 |
| Ambulatório | DATASUS – SIA/SUS, por local de residência | valor aprovado do atendimento ambulatorial por faixa etária, 2014–2025; e, em separado, o grupo Medicamentos, 2021–2023 |
| Despesa estadual | Tesouro Nacional – SICONFI (DCA) | despesa dos governos estaduais na função Saúde, por subfunção, 2014–2025 (sem idade) |
| Preços | IBGE – IPCA | correção monetária (reais de 2023) |

**O que chamamos de “gasto assistencial”:** o valor aprovado pela tabela do SUS em internações e ambulatório, que tem a idade do paciente. É uma fatia do gasto público em saúde (R$ 49 bilhões em 2023), não o total: ficam fora a atenção básica, a folha, os municípios, a rede privada e o que não segue a tabela.

Tabelas de análise em `data/processed/`: `gasto_saude_faixa_etaria_uf_ano.csv` (principal), `perfil_uf_saude_etaria.csv` (uma linha por UF) e `cenario_gasto_saude_uf_ano.csv` (cenário 2023–2070). As tabelas de PIB, finanças e previdência da proposta original continuam no repositório, mas não são usadas nos notebooks (D25).

Endereço, data de acesso e *hash* de cada arquivo: [`data/raw/MANIFESTO.csv`](data/raw/MANIFESTO.csv).
Definição, unidade, fonte, cálculo e limitações de cada variável: [`docs/dicionario_de_dados.md`](docs/dicionario_de_dados.md) e `data/processed/dicionario_gasto_saude_faixa_etaria.csv`.

## 4. Como reproduzir

Pré-requisitos: [Git](https://git-scm.com) e [Docker Desktop](https://www.docker.com/products/docker-desktop/) (aberto).

    git clone https://github.com/Devjotapedro/projeto-final-data-science.git
    cd projeto-final-data-science

    # 1) refaz limpeza, indicadores, dicionário e relatório de qualidade a partir de data/raw (~1 min)
    docker compose run --rm pipeline

    # 2) confere as tabelas (chaves, cobertura, unidades, consistência)
    docker compose run --rm pipeline pytest

    # 3) abre os notebooks em http://localhost:8888
    docker compose up jupyter

Os notebooks devem ser executados em ordem (`01` → `04`), com *Run → Run All Cells*. O notebook `01` gera as tabelas por faixa etária que os demais leem; por isso os testes do passo 2 pressupõem que ele já foi executado (as tabelas geradas estão versionadas).

Para baixar os dados novamente das fontes oficiais (1 a 2 horas; os portais são lentos):

    docker compose run --rm pipeline python -m envelhecimento.pipeline --coletar --forcar

<details>
<summary>Sem Docker</summary>

Python 3.12:

    python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt && pip install -e .
    python -m envelhecimento.pipeline
    pytest
    jupyter lab

</details>

## 5. Organização do repositório

    ├── README.md
    ├── requirements.txt · pyproject.toml     dependências (versões fixadas)
    ├── Dockerfile · docker-compose.yml       ambiente reproduzível
    ├── data/
    │   ├── raw/          arquivos originais das fontes + MANIFESTO.csv
    │   ├── interim/      uma tabela limpa por fonte
    │   └── processed/    tabelas de análise + dicionário de dados
    ├── src/envelhecimento/
    │   ├── config.py     recorte temporal, ano-base dos preços, definição de idoso
    │   ├── fontes/       um módulo por fonte: baixar() e limpar()
    │   ├── features.py   indicadores e montagem do painel
    │   ├── validacao.py  relatório de qualidade
    │   ├── dicionario.py definição de cada variável
    │   ├── graficos.py   estilo único dos gráficos
    │   └── pipeline.py   execução de ponta a ponta
    ├── notebooks/        01 preparação · 02 exploração · 03 inferência · 04 agrupamento
    ├── docs/             decisões, dicionário de dados, relatório de qualidade
    ├── figures/          gráficos exportados pelos notebooks
    ├── slides/           apresentação final (PDF)
    └── tests/            testes automáticos das tabelas finais

Fluxo dos dados:

    portais oficiais ──baixar()──▶ data/raw ──limpar()──▶ data/interim ──features──▶ data/processed ──▶ notebooks
                                      │                                                   │
                                MANIFESTO.csv                          dicionário · relatório de qualidade · testes

## 6. Preparação dos dados – resumo

Os dados chegam em formatos bem diferentes e exigiram tratamento, descrito passo a passo no [notebook 01](notebooks/01_dados_e_preparacao.ipynb):

| Fonte | Como chega | Principais tratamentos |
|---|---|---|
| IBGE população | planilha larga (um ano por coluna), Brasil/regiões/UFs e sexos empilhados | formato longo; separação por nível geográfico; agregação nas 12 faixas etárias do DATASUS; conferência de totais |
| DATASUS | páginas HTML com tabela em texto, vírgula decimal, `-` como zero, código e nome na mesma célula | extração, conversão numérica, remoção de totais e ignorados, empilhamento |
| SICONFI | ~260 mil linhas (uma por conta contábil) | seleção de contas pelo código (o plano de contas mudou em 2018); estágio da despesa |

Decisões centrais (todas em [`docs/decisoes.md`](docs/decisoes.md)), com o motivo de cada uma:

| Decisão | Parâmetro | Por quê |
|---|---|---|
| Idoso | 60 anos ou mais | Estatuto da Pessoa Idosa; mesma definição do IBGE e do Ministério da Saúde |
| Valores | reais de 2023, pelo IPCA | comparar anos sem o efeito da inflação |
| Unidade da inferência | 27 UFs (média de 2021–2023) | anos do mesmo estado não são independentes |
| Ambulatório | expandido pela cobertura do ano (D27) | só 56% a 70% do valor tem idade; sempre mostramos também o resultado sem expansão |
| Medicamentos | **não** repartidos por idade (D28) | a regra de 71% para idosos não se sustenta frente ao dado medido (19% a 38% no SIA) |
| Série | 2014–2025 (D26) | SIH e SIA completos; resultados sobre taxas mostrados com três anos finais |
| Ausentes e extremos | única imputação: a idade no ambulatório (D27); extremos investigados, não removidos | as demais ausências são estruturais; extremos documentados caso a caso |

## 7. Principais resultados

**Demografia**
- A participação de pessoas de 60+ na população brasileira passou de 8,7% (2000) para 16,6% (2025); as projeções do IBGE indicam 24,3% em 2040, com mais idosos que crianças a partir de 2029.
- O envelhecimento é desigual, e os estados que já eram mais envelhecidos em 2014 foram os que mais ganharam pontos até 2025 (ρ de Spearman = 0,71).

**Uso do hospital e gasto por idade**
- Em 2023, a taxa de internação no SUS foi de 192 por mil aos 80+, contra 65 por mil aos 20–29; a permanência média (6,7 contra 3,6 dias) e a mortalidade hospitalar (18,1% contra 0,6%) também crescem com a idade.
- O SUS gastou, em internações e ambulatório, R$ 620 por pessoa de 60+ e R$ 160 por pessoa de 0 a 59 anos em 2023 (3,86 vezes). A diferença aparece nas 27 UFs: razão mediana de 3,87 (IC 95%: 3,58 a 3,96; Wilcoxon pareado, p < 0,001). O resultado não depende da expansão do ambulatório (3,80 sem ela).
- Os idosos eram 12,0% da população e 35,7% do gasto assistencial em 2014; em 2025, 16,6% e 43,2%.
- Entre 2014 e 2025, as internações de idosos cresceram 65%; a decomposição atribui 51 pontos ao aumento e ao envelhecimento da população idosa e 14 pontos à variação das taxas. O efeito demográfico é o maior em 24 das 27 UFs (diferença mediana de +38,6 pontos; IC 95%: 27,9 a 57,2). A alta das taxas concentra-se em 2024–2025: até 2023 não há evidência de mudança (p = 0,17).

**Inferência (pergunta principal)**
- Entre as 27 UFs (média 2021–2023), a participação de idosos e a despesa estadual em saúde por habitante têm associação **negativa** (ρ de Spearman = −0,59; IC 95% por *bootstrap*: −0,86 a −0,20; p por permutação = 0,002). Rejeitamos a hipótese de ausência de associação a 5%. O resultado é negativo sem qualquer UF (−0,69 a −0,54) e em todos os anos de 2014 a 2025 (−0,39 a −0,61). Os governos dos estados mais jovens são os que mais gastam em saúde por habitante: a despesa estadual não acompanha a estrutura etária.
- O gasto assistencial do SUS por habitante, ao contrário, é maior nos estados mais envelhecidos (ρ = 0,79; p após Holm < 0,001). Para o gasto por idoso, a associação é positiva (ρ = 0,42), mas não se sustenta após a correção de Holm (p = 0,097).
- Dentro de cada estado ao longo do tempo (efeitos fixos de UF e ano, n = 324), não há evidência de que envelhecer mude o gasto assistencial por habitante (coeficiente +0,012; IC 95%: −0,100 a +0,124).

**Cenário demográfico**
- Mantido o gasto por pessoa de cada faixa etária de 2023 e variando só a população (projeções do IBGE), o gasto assistencial seria 28% maior em 2040, com a população 4% maior; a fatia dos idosos passaria de 42% para 54%, e o gasto por pessoa em idade ativa (15–59) subiria 30%. É um cenário, não uma previsão.

**Agrupamento exploratório (complementar, k = 3)**
- Três perfis, que formam regiões sem que a localização tenha entrado no cálculo: Norte, MT e DF (mais jovens, menor gasto assistencial por habitante, maior crescimento no cenário: +41% até 2040); Nordeste, TO e RJ (mais idosos de 80+, menos internação, menor gasto por idoso); Centro-Sul e PE (mais envelhecidos, mais internação, maior gasto por idoso). Silhueta de 0,28: são tendências, não fronteiras. A partição não muda com as premissas testadas (D29).

**Conclusão.** O envelhecimento já pesa no gasto assistencial do SUS: um idoso custa cerca de quatro vezes mais que uma pessoa mais jovem, em todos os estados, e o crescimento das internações de idosos vem sobretudo de haver mais idosos. A despesa dos governos estaduais, porém, não acompanha a idade da população: ela é menor, por habitante, onde há mais idosos. Mantidos os valores de hoje, a demografia sozinha elevaria o gasto assistencial em cerca de 28% até 2040, sobre uma população em idade ativa que encolhe.

Figuras em [`figures/`](figures/); tabelas e código nos notebooks.

## 8. Limitações

- **Associação não é causalidade.** Estados mais envelhecidos também diferem em renda, urbanização, oferta de serviços e cobertura de planos de saúde.
- **Dados agregados por estado** não permitem conclusões sobre indivíduos.
- **27 unidades:** só associações moderadas ou fortes são detectáveis; os intervalos de confiança são largos.
- **Gasto assistencial** é o valor da tabela do SUS em internações e ambulatório: não é o custo real nem o gasto total, e não inclui atenção básica, rede privada nem medicamentos de compra centralizada.
- **Ambulatório:** cerca de um terço do valor não tem idade registrada e foi estimado pela cobertura do ano (D27); os resultados principais foram conferidos sem essa estimativa.
- **Despesa estadual** (SICONFI) é só a do governo estadual, sem municípios nem União, e não tem abertura por idade.
- **Correção monetária pelo IPCA:** a tabela do SUS quase não é reajustada, então quedas do valor real não significam menos atendimento.
- **Período 2014–2025** inclui a recessão de 2015–2016 e a pandemia; resultados sobre a variação das taxas dependem do ano final.
- **População após 2022** é projeção; o cenário é uma possibilidade, não uma previsão.
- Trabalho acadêmico com dados públicos agregados; não certifica conformidade jurídica no uso dos dados.

**Melhorias futuras:** medir os medicamentos por idade em toda a série (SIA, grupo 06); incluir a atenção básica quando houver valor por atendimento; levar a montagem das tabelas por faixa etária do notebook 01 para o pipeline.

## 9. Contribuições

| Integrante | Contribuições |
|---|---|
| João Pedro | Estrutura do repositório e ambiente; coleta automatizada das fontes; limpeza, integração e indicadores; dicionário de dados, relatório de qualidade e testes; exploração de demografia; revisão final (conferência do gasto com medicamentos, sensibilidades, registro das decisões D25 a D29, apresentação final) |
| Lucas | Análise de saúde (internações, gasto por faixa etária, decomposição); notebook 03 (inferência estatística, testes pareados e interpretações); interpretações dos notebooks 01, 02 e 04 |
| Danilo | Tabelas de gasto por faixa etária e cenário demográfico (notebook 01); notebook 04 (agrupamento exploratório, validação, PCA e mapa) |

A divisão foi ajustada em relação à proposta inicial: a integração dos dados, prevista para Danilo, ficou com João Pedro; a inferência passou para Lucas, por ser a continuação da análise de saúde; e, com a mudança de escopo (D25), Danilo passou das frentes fiscal e previdenciária para as tabelas por faixa etária e o agrupamento. O ajuste está registrado aqui conforme pede o material da disciplina. Todos os integrantes revisam as definições, os resultados e as conclusões.
