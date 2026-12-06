# O Brasil está preparado para envelhecer?

**Transição demográfica, saúde pública, previdência e capacidade fiscal dos estados**

Projeto integrador da disciplina **IMD1151 – Ciência de Dados** (IMD/UFRN), 3ª unidade.
Prof. Dr. André Fonseca · Apresentação: 7 de dezembro de 2026

| Integrante | Frente principal |
|---|---|
| João Pedro | Arquitetura do projeto, coleta e preparação dos dados; demografia e economia regional |
| Lucas | Saúde (internações e gasto); inferência estatística (associação entre envelhecimento e gasto estadual em saúde) |
| Danilo | Capacidade fiscal e previdência; agrupamento dos estados por perfil demográfico, econômico e de gasto em saúde |

---

## 1. Pergunta e trilha

**Pergunta central.** Em que medida o envelhecimento populacional brasileiro pode pressionar os gastos públicos com saúde e previdência e a capacidade fiscal dos estados de financiá-los?

| # | Subpergunta | Como é investigada |
|---|---|---|
| 1 | **Saúde** – como o envelhecimento se relaciona com as internações hospitalares e com o gasto estadual em saúde? | painel UF × ano; descrição e inferência |
| 2 | **Previdência** – como evoluem as receitas e despesas do RGPS diante da mudança demográfica? | série nacional; descrição |
| 3 | **Capacidade fiscal** – que características tornam alguns estados mais vulneráveis? | perfis estaduais; descrição e agrupamento exploratório |

**Trilha escolhida: A – Inferência estatística.**
Pergunta inferencial principal: *entre as unidades da federação, a participação de idosos na população está associada à despesa estadual em saúde por habitante?* (correlação de Spearman, teste de permutação e intervalo de confiança por *bootstrap*).

> O projeto estuda **associações** em dados observacionais agregados por estado. Ele não permite afirmar que o envelhecimento *causa* aumento de gasto ou déficit.

## 2. Situação atual

| Etapa (documentação da análise) | Onde está | Situação |
|---|---|---|
| 1 · Problema | este README | ✅ |
| 2 · Dados | [`data/README.md`](data/README.md), [`docs/dicionario_de_dados.md`](docs/dicionario_de_dados.md) | ✅ |
| 3 · Preparação | [`notebooks/01_dados_e_preparacao.ipynb`](notebooks/01_dados_e_preparacao.ipynb), [`docs/decisoes.md`](docs/decisoes.md), [`docs/relatorio_qualidade.md`](docs/relatorio_qualidade.md) | ✅ |
| 4 · Exploração | [`notebooks/02_exploracao.ipynb`](notebooks/02_exploracao.ipynb) | 🟡 demografia e economia concluídas; saúde, fiscal e previdência com gráficos prontos e interpretação em andamento |
| 5 · Método · 6 · Resultados | [`notebooks/03_inferencia.ipynb`](notebooks/03_inferencia.ipynb) | ✅ estrutura, código, decisões e interpretação revisados (em conferência final do grupo) |
| (complementar) Agrupamento | [`notebooks/04_agrupamento.ipynb`](notebooks/04_agrupamento.ipynb) | ✅ escopo aprovado pelo professor; `k = 4`, validação externa, PCA, mapa geográfico e interpretação concluídos |
| 7 · Limitações | seção 8 | 🟡 |
| 8 · Conclusão · 9 · Contribuições | seções 7 e 9 | 🟡 |

## 3. Dados

Unidade de observação principal: **uma UF em um ano** (27 UFs × 2014–2023 = 270 observações).
Todas as fontes são oficiais e públicas, e foram coletadas por código.

| Dimensão | Fonte | O que fornece |
|---|---|---|
| Demografia | IBGE – Projeções da População (Revisão 2024) | população por idade, UF e ano, 2000–2070 |
| Saúde – demanda | DATASUS – SIH/SUS, por local de residência | internações, valor aprovado, permanência e óbitos por faixa etária, 2008–2025 |
| Saúde – valor pago pelo SUS por idade | DATASUS – SIH/SUS e SIA/SUS, por local de residência | valor aprovado das internações e do atendimento ambulatorial com paciente identificado, por faixa etária, 2014–2025 |
| Saúde – gasto e finanças | Tesouro Nacional – SICONFI (DCA e RGF) | despesa por função e por subfunção da saúde, receitas e dívida dos governos estaduais, 2014–2025 |
| Economia | IBGE – Contas Regionais | PIB por UF, 2002–2023 |
| Preços | IBGE – IPCA | correção monetária (reais de 2023) |
| Previdência | Tesouro Nacional – Resultado do Tesouro Nacional | arrecadação e benefícios do RGPS, série **nacional** mensal desde 1997 |

As tabelas derivadas em `data/processed/` consolidam o painel estadual, o perfil estadual por faixa etária (`perfil_uf_saude_etaria.csv`, média 2021–2023) e os cenários de saúde por faixa etária e UF (`cenario_gasto_saude_uf_ano.csv`).

Endereço, data de acesso e *hash* de cada arquivo: [`data/raw/MANIFESTO.csv`](data/raw/MANIFESTO.csv).
Definição, unidade, fonte, cálculo e limitações de cada variável: [`docs/dicionario_de_dados.md`](docs/dicionario_de_dados.md).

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

Os notebooks devem ser executados em ordem (`01` → `04`), com *Run → Run All Cells*.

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
    ├── figures/          gráficos exportados para os slides
    ├── slides/           apresentação
    └── tests/            testes automáticos das tabelas finais

Fluxo dos dados:

    portais oficiais ──baixar()──▶ data/raw ──limpar()──▶ data/interim ──features──▶ data/processed ──▶ notebooks
                                      │                                                   │
                                MANIFESTO.csv                          dicionário · relatório de qualidade · testes

## 6. Preparação dos dados – resumo

Os dados chegam em formatos bem diferentes e exigiram tratamento, descrito passo a passo no [notebook 01](notebooks/01_dados_e_preparacao.ipynb):

| Fonte | Como chega | Principais tratamentos |
|---|---|---|
| IBGE população | planilha larga (um ano por coluna), Brasil/regiões/UFs e sexos empilhados | formato longo; separação por nível geográfico; agregação em grupos etários; conferência de totais |
| DATASUS | 72 páginas HTML com tabela em texto, vírgula decimal, `-` como zero, código e nome na mesma célula | extração, conversão numérica, remoção de totais e ignorados, empilhamento |
| SICONFI | ~260 mil linhas (uma por conta contábil) | seleção de contas pelo código (o plano de contas mudou em 2018); receita líquida de deduções; estágio da despesa |
| Tesouro (RGPS) | planilha com um mês por coluna, em R$ milhões | transposição; correção mensal pelo IPCA; apenas anos completos |

Decisões centrais (todas em [`docs/decisoes.md`](docs/decisoes.md)): idoso = 60+; valores em **reais de 2023**; despesa **empenhada**; SICONFI no lugar do SIOPS; previdência em tabela nacional separada; ausências não imputadas; extremos investigados, não removidos automaticamente.

## 7. Principais resultados

> **Situação: preliminares.** Os resultados descritivos de demografia e economia estão consolidados. Os de saúde, finanças e previdência, a inferência e o agrupamento exploratório já foram calculados e revisados, mas passam pela conferência final do grupo antes da apresentação.

**Demografia (consolidado)**
- A participação de pessoas de 60+ na população brasileira passou de 8,7% (2000) para 15,6% (2023); as projeções do IBGE indicam 24,3% em 2040 e 37,8% em 2070, com mais idosos que crianças a partir de 2029.
- O envelhecimento é desigual: 20,0% no RS contra 8,0% em RR (2023). A distância entre o estado mais velho e o mais jovem aumentou de 9,5 para 12,0 pontos percentuais entre 2014 e 2023.
- Seis estados do Nordeste (BA, CE, PB, PE, PI, RN) estão acima da mediana em envelhecimento e abaixo da mediana em PIB por habitante.

**Saúde, finanças e previdência (preliminar, em revisão)**
- Em 2023, a taxa de internação no SUS foi de 91 por mil na faixa de 60–69 anos e de 192 por mil aos 80+, contra 65 por mil aos 20–29.
- Entre 2014 e 2023, a taxa de internação por idoso ficou praticamente estável (112 → 117 por mil), mas o número de internações de idosos cresceu 42%, acompanhando o crescimento de 37% da população idosa.
- Somando internações e atendimento ambulatorial com paciente identificado, o SUS pagou em 2023 cerca de 490 reais por pessoa de 60+ e 129 reais por pessoa de 0 a 59 anos (3,8 vezes). Os idosos eram 15,6% da população e responderam por 41% desse valor (35% em 2014). A despesa dos governos estaduais não pode ser separada por idade.
- Entre 2014 e 2023, as internações de idosos cresceram 42%; a decomposição atribui 38,5 pontos ao aumento e ao envelhecimento da população idosa e 3,8 pontos à variação das taxas de internação. O efeito demográfico é o maior em 24 dos 27 estados.
- Em um cenário em que cada faixa etária mantém a taxa de 2023 e só a população muda (projeções do IBGE), as internações de idosos seriam 71% maiores em 2040, com a população total 4% maior. É um cenário, não uma previsão.
- Só pelo efeito da população, a demanda do cenário cresce 1,4% ao ano até 2040; entre 2014 e 2023, a receita corrente real dos estados cresceu 3,2% ao ano na mediana, e ficou abaixo do ritmo necessário em 6 dos 27 estados. A demanda do cenário por pessoa de 15 a 59 anos seria 29% maior em 2040. Não projetamos receita: as conclusões são condicionais.
- Na soma dos estados, 70% da despesa estadual em saúde de 2023 foi para assistência hospitalar e ambulatorial e 3% para atenção básica; a classificação por subfunção varia muito entre estados.
- O resultado do RGPS passou de −1,0% do PIB (2014) para −2,8% (2023).

**Inferência (preliminar, em revisão)**
- Entre as 27 UFs (média 2021–2023), a participação de idosos e a despesa estadual em saúde por habitante têm associação **negativa** (ρ de Spearman = −0,59; IC 95% por *bootstrap*: −0,86 a −0,20; p por permutação = 0,002). Os governos dos estados mais jovens — pequenos estados do Norte, com receita por habitante elevada — são os que mais gastam em saúde por habitante. A associação não deve ser lida como efeito do envelhecimento: trata-se de despesa do governo estadual, fortemente ligada à receita disponível (ρ = 0,76 entre receita e gasto por habitante).
- Não se encontrou evidência de associação entre a participação de idosos e a taxa de internação de idosos (ρ = 0,14; IC 95%: −0,29 a 0,50).

**Agrupamento exploratório – perfis estaduais em 6 dimensões etárias e de gasto (k = 4, complementar)**
- Com `k = 4` (silhueta média de 0,29, concordância ARI de 0,68 com Ward e estabilidade *leave-one-out* de 0,91), as 27 UFs se dividem em quatro perfis na média 2021–2023: Grupo 1 (6 UFs mais jovens, menor gasto atual por idoso e forte aceleração projetada até 2040), Grupo 2 (2 polos atípicos — AM e DF — de alta intensidade financeira e de assistência farmacêutica), Grupo 3 (10 UFs em transição etária avançada com menor uso/gasto por idoso no recorte) e Grupo 4 (9 UFs mais envelhecidas e com maior demanda/cobertura assistencial).

Figuras em [`figures/`](figures/); tabelas e código nos notebooks.

## 8. Limitações

- **Associação não é causalidade.** Estados mais envelhecidos também diferem em renda, urbanização, oferta de serviços e cobertura de planos de saúde.
- **Dados agregados por estado** não permitem conclusões sobre indivíduos.
- **27 unidades:** só associações moderadas ou fortes são detectáveis; os intervalos de confiança são largos.
- **Internações do SUS:** contam internações (não pessoas), não incluem a rede privada, e o valor é o da tabela do SUS, não o custo.
- **Gasto em saúde:** despesa do **governo estadual** na função Saúde (não inclui municípios nem União, nem separa o gasto com idosos). Fonte alterada do SIOPS para o SICONFI.
- **Correção monetária pelo IPCA**, não pelo deflator do PIB de cada UF.
- **Previdência:** uma única série nacional, influenciada também por regras, salário mínimo e mercado de trabalho.
- **Período 2014–2023** inclui a recessão de 2015–2016 e a pandemia.
- **População após 2022** é projeção; cenários são possibilidades, não previsões.
- Trabalho acadêmico com dados públicos agregados; não certifica conformidade jurídica no uso dos dados.

## 9. Contribuições

| Integrante | Contribuições |
|---|---|
| João Pedro | Estrutura do repositório e ambiente; coleta automatizada das seis fontes; limpeza, integração e indicadores; dicionário de dados, relatório de qualidade e testes; notebook 01; exploração de demografia e economia |
| Lucas | Análise de saúde (internações, valor pago pelo SUS por faixa etária e cenários/decomposição); notebook 03 (inferência estatística, testes complementares e visualização) |
| Danilo | Análise fiscal e previdenciária; notebook 04 (agrupamento exploratório em 6 dimensões etárias/de gasto, validação k = 4, PCA, mapa geográfico e registro de decisões) |

A divisão foi ajustada em relação à proposta inicial: a integração dos dados, prevista para Danilo, ficou com João Pedro; a inferência passou para Lucas, por ser a continuação da análise de saúde; e Danilo ficou com a capacidade fiscal, a previdência e o agrupamento. O ajuste está registrado aqui conforme pede o material da disciplina. Todos os integrantes revisam as definições, os resultados e as conclusões.