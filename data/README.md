# Dados

Todos os dados são **públicos, agregados e sem informação pessoal**, obtidos por código nos portais oficiais.
Os arquivos originais estão versionados aqui para que o projeto rode sem depender da disponibilidade dos portais.

| Pasta | Conteúdo | Pode editar à mão? |
|---|---|---|
| `raw/` | arquivos originais, exatamente como vieram da fonte, e `MANIFESTO.csv` | **não** |
| `interim/` | uma tabela limpa e padronizada por fonte | não (gerado pelo pipeline) |
| `processed/` | tabelas de análise e `dicionario_de_dados.csv` | não (gerado pelo pipeline) |

## Fontes e versões

| Pasta em `raw/` | Fonte | Conteúdo | Acesso |
|---|---|---|---|
| `ibge_populacao/` | IBGE – Projeções da População, **Revisão 2024** | população por idade simples, sexo, UF e ano (2000–2070) | [ftp.ibge.gov.br](https://ftp.ibge.gov.br/Projecao_da_Populacao/Projecao_da_Populacao_2024/) |
| `datasus_sih/` | Ministério da Saúde – DATASUS, **SIH/SUS** (TABNET) | internações, valor, permanência e óbitos por UF de residência, faixa etária e ano (2008–2025) | [TABNET](http://tabnet.datasus.gov.br/cgi/deftohtm.exe?sih/cnv/nruf.def) |
| `datasus_sia/` | Ministério da Saúde – DATASUS, **SIA/SUS** (TABNET) | valor aprovado da produção ambulatorial por UF de residência e faixa etária (2014–2025, um arquivo por semestre); e o mesmo recorte só para o grupo de procedimento 06 Medicamentos (2021–2023, um arquivo por ano) | [TABNET](http://tabnet.datasus.gov.br/cgi/deftohtm.exe?sia/cnv/qbuf.def) |
| `siconfi/` | Tesouro Nacional – **SICONFI** (DCA Anexos I-C e I-E; RGF Anexo 02) | receitas, despesas por função e dívida dos governos estaduais (2014–2025) | [API SICONFI](https://apidatalake.tesouro.gov.br/docs/siconfi/) |
| `ibge_pib/` | IBGE – Contas Regionais (SIDRA, tabela 5938) | PIB a preços correntes por UF (2002–2023) | [SIDRA](https://sidra.ibge.gov.br/tabela/5938) |
| `bcb_pib/` | Banco Central – SGS, série 1207 | PIB anual do Brasil a preços correntes | [SGS](https://www3.bcb.gov.br/sgspub/) |
| `ibge_ipca/` | IBGE – IPCA (SIDRA, tabela 1737) | número-índice mensal | [SIDRA](https://sidra.ibge.gov.br/tabela/1737) |
| `tesouro_rtn/` | Tesouro Nacional – **Resultado do Tesouro Nacional**, série histórica | arrecadação e benefícios do RGPS, BPC (mensal, desde 1997) | [Tesouro Transparente](https://www.tesourotransparente.gov.br/ckan/dataset/resultado-do-tesouro-nacional) |
| `ibge_malha/` | IBGE – API de malhas | polígonos das UFs (mapas) | [API](https://servicodados.ibge.gov.br/api/docs/malhas) |

A data de acesso, o endereço exato e o SHA-256 de **cada arquivo** estão em [`raw/MANIFESTO.csv`](raw/MANIFESTO.csv).

## Condições de uso

- IBGE, DATASUS e Banco Central: dados abertos de órgãos públicos federais, de uso livre com citação da fonte.
- Tesouro Nacional (SICONFI e RTN): Licença Aberta para Bases de Dados (ODbL).

Este é um trabalho acadêmico e não certifica conformidade jurídica no uso dos dados.

## Como obter os dados de novo

```bash
# baixa apenas o que estiver faltando em data/raw
docker compose run --rm pipeline python -m envelhecimento.pipeline --coletar

# baixa tudo de novo (as fontes são revisadas periodicamente; os números podem mudar)
docker compose run --rm pipeline python -m envelhecimento.pipeline --coletar --forcar
```

O download completo leva de 1 a 2 horas: o TABNET do DATASUS responde devagar (72 consultas) e a API do
SICONFI limita a frequência de chamadas (cerca de 950). Se uma consulta falhar, basta repetir o comando: ele
continua de onde parou.

## Tabelas finais (`processed/`)

| Arquivo | Uma linha é… | Cobertura |
|---|---|---|
| `painel_uf_ano.csv` | uma UF em um ano | 27 UFs × 2014–2023 |
| `perfil_uf.csv` | uma UF (média de 3 anos) | 27 UFs, 2021–2023 |
| `demografia_uf_ano.csv` | uma UF em um ano | 27 UFs × 2000–2070 |
| `demografia_brasil_ano.csv` | o Brasil em um ano | 2000–2070 |
| `internacoes_uf_ano_faixa.csv` | uma UF, um ano e uma faixa etária | 27 UFs × 2008–2025 × 12 faixas |
| `previdencia_brasil_ano.csv` | o Brasil em um ano | 1997–2025 |
| `gasto_sus_uf_ano_faixa.csv` | uma UF, um ano e uma faixa etária (valor pago pelo SUS: internações + ambulatório) | 27 UFs × 2014–2025 × 12 faixas |
| `cobertura_sia_ano.csv` | o Brasil em um ano (parcela do valor ambulatorial com UF e idade) | 2014–2025 |
| `saude_subfuncao_uf_ano.csv` | uma UF, um ano e uma subfunção da saúde | 27 UFs × 2014–2025 |
| `cenario_demografico_uf_ano.csv` | uma UF em um ano (cenário em que só a população muda) | 27 UFs × 2023–2060 |

A descrição de cada coluna está em [`docs/dicionario_de_dados.md`](../docs/dicionario_de_dados.md).
