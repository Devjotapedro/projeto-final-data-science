# Registro de decisões

Toda escolha que afeta os resultados fica registrada aqui, com o motivo e a consequência.
O material da disciplina pede que mudanças de escopo sejam **justificadas e registradas**; este é o lugar.

**Como acrescentar uma decisão:** copie o modelo no fim do arquivo, numere em sequência e faça o commit junto com a mudança no código ou no notebook.

---

## Escopo

### D01 · Trilha A (inferência) como eixo; agrupamento como complemento condicionado
- **Decisão:** o projeto segue a **Trilha A – Inferência estatística**. O agrupamento dos estados (notebook 04) é complemento exploratório e só entra na entrega **se o professor aprovar o escopo**.
- **Motivo:** o material da disciplina pede *uma* trilha e diz que agrupamento exige aprovação específica. A proposta original tratava o agrupamento como modelo principal; ajustamos para que o projeto esteja completo mesmo sem ele.
- **Consequência:** as subperguntas 1 e 2 são respondidas com descrição e inferência; a subpergunta 3 (perfis estaduais) é respondida de forma descritiva e, se aprovado, com o agrupamento.
- **Atualização (01/12/2026, João Pedro):** o grupo decidiu **usar o agrupamento** como complemento exploratório da subpergunta 3, e **o professor aprovou a inclusão**. A Trilha A continua sendo o eixo avaliado.

### D02 · Unidade de observação e período
- **Decisão:** painel **UF × ano**, 27 UFs, **2014–2023** (270 observações).
- **Motivo:** é a interseção das fontes: as finanças estaduais (SICONFI/DCA) existem na API desde 2014; o PIB por UF vai até 2023.
- **Consequência:** as demais tabelas mantêm seus períodos completos (demografia 2000–2070; internações 2008–2025; previdência 1997–2025) e servem de contexto.

### D03 · Idoso = 60 anos ou mais
- **Motivo:** definição legal brasileira (Lei 10.741/2003) e único corte possível no SIH/SUS, cujas faixas são decenais (60–69, 70–79, 80+).
- **Consequência:** a população em idade ativa é 15–59. As colunas `pop_65_mais` e `pct_65_mais` existem só para comparação internacional.

### D04 · Previdência como série nacional separada
- **Decisão:** o RGPS fica em `previdencia_brasil_ano.csv` e **não** entra no painel estadual.
- **Motivo:** a fonte só existe em nível nacional. Repetir o valor nacional em cada UF criaria 27 observações falsas.
- **Consequência:** a subpergunta 2 é respondida com análise descritiva e associação entre variações anuais, sem modelo estadual.

## Fontes

### D05 · Gasto em saúde: SICONFI (DCA) no lugar do SIOPS
- **Decisão:** a despesa em saúde vem da **DCA, Anexo I-E, função 10 – Saúde**, declarada pelos governos estaduais ao Tesouro.
- **Motivo:** o SIOPS, previsto na proposta, não oferece acesso automatizado; o SICONFI cobre as 27 UFs com o mesmo demonstrativo, traz também as receitas e permite coleta reproduzível. A proposta já previa reduzir o escopo do gasto caso o SIOPS não fosse compatível.
- **Consequência (limitação):** medimos a despesa do **governo estadual** na função Saúde. Não é o gasto público total em saúde no território (faltam municípios e União) nem o conceito legal de “ações e serviços públicos de saúde” (ASPS). `desp_saude_pct_receita` não é o percentual mínimo constitucional.

### D06 · Internações por local de residência e ano de processamento
- **Decisão:** SIH/SUS tabulado por **UF de residência** do paciente e pelo **ano de processamento** da AIH.
- **Motivo:** residência evita atribuir a um estado as internações de pacientes de fora; o ano de processamento é o padrão do TABNET e tem série fechada.
- **Consequência:** registros com residência ignorada/exterior e com idade ignorada são descartados (volume medido no notebook 01; desprezível).

### D07 · População: Projeções do IBGE, Revisão 2024
- **Decisão:** uma única fonte de população para todo o período, inclusive como denominador das taxas.
- **Motivo:** série homogênea por idade simples, já compatibilizada com o Censo 2022. A “população” informada no SICONFI é ignorada.
- **Consequência:** anos após 2022 são projeção e estão marcados (`populacao_projetada`).

### D08 · Dívida: RGF Anexo 02, posição do 3º quadrimestre
- **Motivo:** é a posição de 31 de dezembro, comparável entre estados e anos.
- **Consequência:** disponível só a partir de 2015; `divida_pct_rcl` é ausente em 2014.

### D17 · Gasto em saúde por idade: valor pago pelo SUS (SIH + SIA), não a despesa do estado
- **Decisão:** a abertura por faixa etária é feita com o **valor aprovado pelo SUS** nas internações (SIH) e no atendimento ambulatorial (SIA), por UF de residência, em `gasto_sus_uf_ano_faixa.csv`. Período: 2014–2025.
- **Motivo:** nenhuma fonte informa a idade do paciente na despesa dos governos estaduais (SICONFI). O valor aprovado pelo SUS é a única medida de gasto em saúde que pode ser separada por idade.
- **Consequência (limitações):** (1) é o valor da tabela do SUS, não o custo real nem a despesa do governo estadual; (2) no ambulatório, só entram os registros que identificam o paciente (APAC e BPA individualizado); o boletim consolidado, sem idade nem residência, fica de fora, e a parcela coberta muda entre anos (`cobertura_sia_ano.csv`); (3) não inclui atenção básica, vigilância nem a rede privada. A comparação mais segura é **entre faixas etárias dentro do mesmo ano**.
- **Por que só a partir de 2014:** as consultas ao TABNET para os anos anteriores não respondiam, e 2014 é também o início do painel. A coleta desta base foi lenta e instável (levou três sessões, entre 2 e 5/12/2026); por isso o coletor pede um semestre por vez, guarda cada arquivo assim que chega e, se o servidor travar, segue com os anos completos e avisa quais faltam.
- **Data / quem:** 02/12/2026, João Pedro.

### D18 · Composição da despesa estadual em saúde por subfunção
- **Decisão:** a despesa da função Saúde (DCA, Anexo I-E) é aberta por subfunção em `saude_subfuncao_uf_ano.csv`: atenção básica, assistência hospitalar e ambulatorial, suporte profilático e terapêutico, vigilância, alimentação e nutrição, administração geral e demais.
- **Motivo:** mostrar o que há no gasto estadual além da assistência hospitalar, com os dados que já tínhamos coletado.
- **Consequência (limitação):** a classificação por subfunção **não é homogênea entre estados** (alguns lançam a folha de pagamento em “Administração geral”, outros na assistência) e a conta de administração só aparece de forma consistente a partir de 2018. A composição é descritiva; não entra na inferência nem no agrupamento.
- **Data / quem:** 02/12/2026, João Pedro.

### D19 · Cenário demográfico: só a população muda
- **Decisão:** `cenario_demografico_uf_ano.csv` projeta internações e valor pago pelo SUS de 2023 a 2060 mantendo fixos, em cada UF e faixa etária, a taxa de internação e o valor por pessoa de 2023, e variando apenas a população conforme as Projeções do IBGE (Revisão 2024).
- **Motivo:** é o “cenário tendencial” previsto na proposta; isola o efeito do tamanho e da idade da população.
- **Consequência (limitação):** **não é previsão**. Tecnologia, preços, oferta de serviços, cobertura de planos e a própria saúde dos idosos mudam e ficam de fora; o ano-base é um único ano (2023). Os resultados devem ser redigidos sempre no condicional (“se as taxas de 2023 se mantivessem…”).
- **Data / quem:** 05/12/2026, João Pedro.

### D20 · Receita: não projetamos; comparamos o ritmo necessário com o ritmo passado
- **Decisão:** em vez de projetar a receita dos estados, calculamos (a) o crescimento anual da demanda no cenário demográfico até 2040 (“ritmo necessário”) e o comparamos com o crescimento real da receita corrente entre 2014 e 2023 (“ritmo passado”, pela tendência do período); e (b) a demanda do cenário por pessoa de 15 a 59 anos.
- **Motivo:** não existe projeção oficial de arrecadação ou de PIB por UF; qualquer taxa escolhida seria hipótese sem base. A população em idade ativa, ao contrário, tem projeção oficial do IBGE.
- **Consequência (limitação):** o ritmo necessário é um piso (só demografia; exclui preço e tecnologia); o passado inclui recessão e pandemia e não garante o futuro; comparam-se ritmos de grandezas diferentes (valor da tabela do SUS e receita do governo estadual); o SUS também é financiado por União e municípios. As conclusões são condicionais (“se o ritmo da última década se repetisse…”).
- **Casos frágeis:** DF (receita distorcida pelo salto de 2015–2016, caso C02) e RS (queda brusca da receita registrada em 2020, a conferir na DCA).
- **Data / quem:** 05/12/2026, João Pedro.

### D21 · Inferências complementares sobre idosos e SUS (exploratórias)
- **Decisão:** além da pergunta principal (idosos × despesa estadual em saúde), o notebook 03 traz na seção 4.5 quatro testes complementares, com uma observação por UF: (A) taxa de internação de idosos × não idosos; (B) taxa de internação de idosos em 2014 × 2023; (C) efeito demografia × efeito taxa da decomposição; (D) % de idosos × valor pago pelo SUS por idoso. A, B e C usam Wilcoxon pareado com intervalo da mediana por *bootstrap*; D usa Spearman com permutação, *bootstrap* e correção de Holm.
- **Motivo:** a pergunta principal fala do orçamento estadual; faltava base de teste para as afirmações sobre o uso do SUS pelos idosos, que até então eram só descritivas.
- **Consequência (limitações):** os testes foram definidos depois da exploração e são **exploratórios**; a pergunta principal não muda. Em B, não rejeitar a hipótese nula não autoriza dizer que a taxa não mudou. C testa parcelas de uma decomposição contábil, que não prova causa. Em D, o valor por idoso pode refletir oferta de serviços, e não necessidade.
- **Data / quem:** 05/12/2026, João Pedro. Interpretação a cargo de Lucas.

### D22 · Confirmação da pergunta principal e nível de significância da inferência (notebook 03)
- **Decisão:** confirmar como pergunta inferencial principal a associação transversal entre a proporção de idosos (`pct_60_mais`) e a despesa estadual em saúde por habitante (`desp_saude_pc_real`) nas 27 UFs (média 2021–2023), adotando nível de significância de **5%** (alfa = 0,05) antes da leitura dos p-valores, com correlação de Spearman, teste de permutação (10.000 reamostragens), intervalo de confiança de 95% por *bootstrap* e correção de Holm para os testes secundários.
- **Motivo:** cumprir a regra da Trilha A de fixar a hipótese e o critério de decisão antes de examinar os resultados, além de evitar pseudorreplicação (usando n = 27 médias estaduais em vez de 270 linhas de painel) e controlar a inflação de erro tipo I nas comparações múltiplas.
- **Consequência (limitação):** análise observacional transversal sobre 27 UFs (não estabelece relação causal nem acompanha dinâmica temporal dentro de cada estado).
- **Data / quem:** 06/12/2026, Lucas.

### D23 · Variáveis e exclusão de indicadores macroeconômicos/fiscais no agrupamento (notebook 04)
- **Decisão:** substituir os antigos indicadores macroeconômicos e fiscais (`pib_pc_real`, `dependencia_transferencias_pct`, `divida_pct_rcl`) por **6 dimensões demográficas, assistenciais e de gasto por faixa etária** (`pct_60_mais`, `prop_80_nos_idosos`, `tx_internacao_60_mais`, `permanencia_media_60_mais`, `gasto_por_idoso_real`, `razao_gasto_idoso_nao_idoso`), padronizadas via `StandardScaler` (`perfil_uf_saude_etaria.csv`, média 2021–2023). Variáveis externas (`pct_gasto_idosos`, `gasto_saude_etaria_pc_real`, `gasto_af_idoso_pc_real`, `desp_saude_siconfi_pc_real`, `cresc_gasto_proj_2023_2040_pct`) ficam fora do treino e são usadas apenas para validação externa.
- **Motivo:** alinhar o agrupamento ao recorte final do estudo (saúde por faixa etária e pressão demográfica), evitando redundância extrema entre variáveis de entrada (|rho| <= 0,85) e impedindo que variáveis em reais dominem taxas e percentuais na distância euclidiana.
- **Consequência:** os grupos passam a refletir perfis de envelhecimento, utilização hospitalar e intensidade geracional de gasto em saúde, e não capacidade fiscal geral.
- **Data / quem:** 06/12/2026, Danilo e Lucas. **Revisada pela D29** (06/12/2026): saem `razao_gasto_idoso_nao_idoso` e o rateio farmacêutico; ficam 5 variáveis.

### D24 · Número de grupos (`k = 4`) e tratamento dos casos extremos no agrupamento (notebook 04)
- **Decisão:** adotar **`k = 4`** no K-Means (mantendo todas as 27 UFs, inclusive o DF e o AM) e incluir projeção PCA 2D e mapa geográfico das UFs apenas como recursos visuais.
- **Motivo:** na faixa avaliada (k = 2..7), `k = 4` obteve a maior silhueta média (**0,29**), elevou a concordância entre K-Means e o método hierárquico de Ward (ARI subiu de **0,46** em `k = 3` para **0,68** em `k = 4`) e aumentou a estabilidade *leave-one-out* (ARI médio de **0,86** para **0,91**, mínimo de **0,69**), dividindo os estados em blocos interpretáveis (`6`, `2`, `10` e `9` UFs) sem isolar nenhuma UF em grupo unitário (como ocorre em `k = 5`).
- **Consequência (limitação):** a silhueta de `0,29` indica estrutura moderada (tendências contínuas, não fronteiras rígidas); o agrupamento permanece complemento exploratório descritivo (não é *ranking* normativo e não implica causalidade).
- **Data / quem:** 06/12/2026, Danilo e Lucas. **Revisada pela D29** (06/12/2026): com a saída do rateio farmacêutico (D28), a escolha passou a `k = 3`.

### D25 · Mudança de escopo: do tripé saúde–previdência–fiscal para o gasto em saúde por idade
- **Decisão:** a pergunta do projeto passa a ser *como o envelhecimento populacional afeta, e afetará, os gastos em saúde no Brasil?* Previdência (RGPS), PIB e capacidade fiscal dos estados saem das análises. Os notebooks `01` a `04` trabalham com o painel UF × ano × faixa etária (`gasto_saude_faixa_etaria_uf_ano.csv`).
- **Motivo:** só na saúde foi possível medir o gasto **por faixa etária** (SIH e SIA têm a idade do paciente); previdência só existe como série nacional e as finanças estaduais não têm abertura por idade. Concentrar o trabalho permitiu aprofundar a pergunta em vez de tratar três temas de forma rasa.
- **Consequência:** as subperguntas 2 (previdência) e 3 (capacidade fiscal) da proposta não são respondidas. O código e as tabelas dessas frentes (`painel_uf_ano.csv`, `previdencia_brasil_ano.csv`, D17, D20) permanecem no repositório como registro, mas não alimentam os notebooks. O agrupamento, aprovado pelo professor (D01), passa a descrever perfis de envelhecimento e uso do SUS (D23, D29).
- **Data / quem:** 05–06/12/2026, grupo.

### D26 · Série estendida até 2025
- **Decisão:** o painel por faixa etária cobre 2014–2025 (12 anos), e não mais 2014–2023.
- **Motivo:** SIH e SIA já têm 2024 e 2025 completos, e o recorte de 2023 era imposto pelo PIB estadual, que saiu do escopo (D25).
- **Consequência (limitação):** a população de 2023 em diante é projeção do IBGE, o que afeta o denominador das taxas. Resultados sobre a variação das taxas dependem do ano final: a taxa de internação de idosos não muda de forma detectável até 2023 e sobe em 2024–2025. Os notebooks `02` e `03` mostram os três recortes (2019, 2023 e 2025).
- **Data / quem:** 05/12/2026, Danilo.

### D27 · Ambulatório (SIA) expandido pela cobertura do ano
- **Decisão:** o valor ambulatorial com idade registrada é multiplicado por `100 / pct_sia_identificado` do ano (1,76 em 2014; 1,53 em 2023; 1,44 em 2025), gerando `valor_sia_est_real`.
- **Motivo:** a parcela identificada sobe de 56% para 70% no período; sem a correção, a melhora do registro seria lida como aumento de gasto.
- **Consequência (limitação):** supõe que a parcela sem idade (boletins consolidados, BPA-C) tem o mesmo perfil etário da identificada, o que não é verificável. Por isso os resultados principais são sempre acompanhados da versão sem expansão (`gasto_saude_faixa_id_real`): a razão de gasto idoso/não idoso é 3,86 com expansão e 3,80 sem (Brasil, 2023).
- **Data / quem:** 05/12/2026, Danilo; sensibilidade acrescentada em 06/12/2026, João Pedro.

### D28 · Despesa estadual com medicamentos não é repartida por idade
- **Decisão:** a despesa dos governos estaduais na subfunção `10.303` (medicamentos e insumos) **não entra** no gasto por faixa etária. A medida principal é o **gasto assistencial**: `gasto_saude_faixa_real = valor_sih_real + valor_sia_est_real`. O rateio antes adotado (71% para 60+, parâmetro de usuários do Programa Farmácia Popular) é mantido apenas como análise de sensibilidade (`valor_af_est_real`, `gasto_saude_faixa_com_af_real`).
- **Motivo:** conferimos o parâmetro com dado medido. No SIA/SUS, grupo de procedimento 06 (medicamentos dispensados com autorização individual, idade em 100% do valor), a fatia dos idosos é de 19,0% (2021), 25,6% (2022) e 37,5% (2023); entre as UFs, a mediana é 16,9% e nenhuma chega a 71%. Além disso, o parâmetro vem de um programa federal e conta usuários, não gasto, e a subfunção depende de como cada estado classifica a despesa (zero em RR, PA e AP).
- **Consequência:** sem o rateio, AM e DF deixam de aparecer como extremos de gasto por idoso (no AM, 64% do valor vinha do rateio). O gasto por idoso em 2023 passa de R$ 796 para R$ 620 e a razão idoso/não idoso de 4,58 para 3,86. **Limitação:** o gasto por idade deixa de fora os medicamentos de compra centralizada; os registrados no SIA (R$ 1,0 bilhão em 2023) já estão no valor ambulatorial.
- **Dado novo:** `data/raw/datasus_sia/sia_medicamentos_valor_aprovado_{2021,2022,2023}.html`, coletados em 06/12/2026 (ver MANIFESTO); limpeza em `fontes/sia.py`; conferência no notebook `01`, seção 4.2.
- **Data / quem:** 06/12/2026, João Pedro, com revisão do grupo.

### D29 · Revisão do agrupamento: 5 variáveis e `k = 3` (substitui parte de D23 e D24)
- **Decisão:** o agrupamento usa 5 variáveis (`pct_60_mais`, `prop_80_nos_idosos`, `tx_internacao_60_mais`, `permanencia_media_60_mais`, `gasto_por_idoso_real`) e `k = 3`.
- **Motivo:** (a) com a D28, `gasto_por_idoso_real` deixa de carregar o rateio farmacêutico, e o grupo formado só por AM e DF desaparece; (b) `razao_gasto_idoso_nao_idoso` é derivada do gasto por idoso (ρ = 0,59), duplicaria a dimensão financeira e é dominada por um estado com registro atípico (AP); (c) `k = 4` eleva a silhueta em 0,01 (0,29 contra 0,28) isolando uma UF em grupo unitário (RR).
- **Validação:** silhueta 0,28; concordância K-Means × Ward (ARI) 0,59; estabilidade *leave-one-out* 0,94 (mínimo 0,56, sem RR). A partição é **idêntica** (ARI = 1,00) com a razão incluída, com o rateio farmacêutico e sem a expansão do SIA.
- **Consequência (limitação):** estrutura moderada (tendências, não fronteiras rígidas); a concordância de 0,59 com Ward mostra que parte das UFs de fronteira muda de grupo conforme o método. Continua sendo complemento exploratório descritivo.
- **Data / quem:** 06/12/2026, João Pedro, com revisão do grupo.

## Preparação

### D09 · Valores monetários a preços de 2023 (IPCA)
- **Decisão:** todo valor em reais é convertido para preços médios de **2023** pelo IPCA médio anual (fluxos mensais do RGPS: IPCA do próprio mês).
- **Motivo:** tornar comparáveis valores de anos diferentes com um índice único, público e mensal.
- **Consequência (limitação):** para o PIB, o ideal seria o deflator implícito de cada UF. Como o índice é o mesmo para todas, a comparação do **nível** entre UFs no mesmo ano não é afetada. Já a **variação anual** (`cresc_pib_real_pct`) mede o poder de compra do PIB, não o volume produzido: em 2020 a mediana das UFs é +2,1%, embora a produção do país tenha caído, porque os preços de exportação subiram muito mais que o IPCA. Essa variável não deve ser apresentada como “crescimento econômico” sem a ressalva.

### D10 · Estágio da despesa: empenhada
- **Decisão:** a despesa **empenhada** é a medida principal; a liquidada é mantida (`desp_saude_liquidada_pc_real`) para análise de sensibilidade.
- **Motivo:** representa a decisão orçamentária do exercício e está disponível para todas as UFs e anos. Estágios não são misturados.

### D11 · Receita corrente líquida de deduções
- **Decisão:** `receita_corrente` = receitas correntes brutas − deduções (transferências constitucionais a municípios, FUNDEB e outras).
- **Motivo:** as deduções passam pelo caixa do estado, mas não estão disponíveis para gasto.
- **Consequência:** não é idêntica à RCL oficial da LRF (que tem outras exclusões). A dependência de transferências é calculada sobre a receita bruta.

### D12 · Contas da receita identificadas pelo código, não pelo nome
- **Motivo:** o plano de contas mudou em 2018 (formato do código e nome de rubricas). Os quatro primeiros níveis do código se mantiveram.

### D13 · Valores ausentes não são imputados
- **Decisão:** ausências permanecem como ausências.
- **Motivo:** as que existem são estruturais (a fonte não cobre o ano), não aleatórias; imputar inventaria informação.
- **Consequência:** análises com `divida_pct_rcl` ou com taxas de crescimento fiscais começam em 2015.

### D14 · Valores extremos não são removidos automaticamente
- **Decisão:** extremos são identificados (`docs/relatorio_qualidade.md`), investigados e mantidos quando legítimos. Análises sensíveis a extremos são apresentadas com e sem eles.
- **Motivo:** orientação da disciplina; um extremo pode ser erro de registro ou observação legítima.

### D15 · Perfil estadual = média de 2021–2023
- **Motivo:** reduz o ruído de um único ano (a proposta sugere médias de 3 anos) e usa o período mais recente com todas as fontes.
- **Consequência:** 2021 ainda carrega efeitos da pandemia sobre internações e gasto.

### D16 · Dados brutos versionados no repositório
- **Motivo:** são públicos, de licença aberta e pequenos; versioná-los garante que o projeto rode mesmo com os portais fora do ar e fixa a versão usada.

---

## Casos investigados (valores extremos e saltos)

Origem: `docs/relatorio_qualidade.md`, seções 6 e 7. Nenhum valor foi alterado ou excluído; a coluna “Situação” diz o que ainda precisa ser conferido na fonte.

| # | Caso | O que foi visto | Avaliação | Decisão | Situação |
|---|---|---|---|---|---|
| C01 | DF – PIB e receita por habitante, todos os anos | 3 a 4 vezes a mediana das UFs | Legítimo: UF-cidade, sede do governo federal | Mantido; análises por postos e refeitas sem o DF | fechado |
| C02 | DF – despesa em saúde e previdência, 2015–2016 | saúde por habitante +79% em 2015, recuo em 2017; receita e transferências sobem junto | Suspeita de mudança de registro contábil dos repasses da União | Mantido com alerta; fora do perfil 2021–2023 | **conferir na DCA** |
| C03 | AC, AP, RR, TO – despesa em saúde por habitante | cerca do dobro da mediana, persistente | Legítimo: pouca população, receita por habitante alta | Mantidos | fechado |
| C04 | MG, RJ, RS, SP – dívida/RCL | 160% a 240% (mediana ~40%) | Legítimo: estados mais endividados | Mantidos | fechado |
| C05 | AP – internações de idosos, 2023 | dobram (5,3 mil → 10,5 mil) e permanecem | Suspeita de mudança de cobertura/registro no SIH | Mantido com alerta; conferir resultados sem o AP | **conferir no TABNET** |
| C06 | MT – despesa em saúde, 2016 | −38% e retorno no ano seguinte | Suspeita de registro incompleto | Mantido com alerta | **conferir na DCA** |
| C07 | Previdência estadual (função 09) – PR 2016, AL 2016, DF, AP, PI, GO | saltos de 40% a 290% em um ano | Mudança de classificação contábil; série não comparável no tempo | Variável só como contexto; **fora** da análise principal e do agrupamento | fechado |
| C08 | RJ 2014–2017 e RR 2022–2023 – permanência média de idosos | 10–11 dias (mediana 6,5) | Plausível, não confirmado | Mantidos | aberto |
| C09 | AP – dívida/RCL, 2017 | linha da DCL ausente no RGF | Ausência na fonte | Não imputado (D13) | fechado |

---

## Pendências e melhorias possíveis

- [x] Aprovação do professor para o agrupamento (D01) — confirmada em 01/12/2026.
- [ ] Conferir na fonte os casos C02, C05 e C06 da tabela acima.
- [ ] Conferir na DCA a queda da receita corrente do RS em 2020 (afeta a comparação da D20).
- [x] Confirmar (antes de ver os resultados finais) a pergunta inferencial principal e o nível de significância do notebook 03 — registrado em D22.
- [x] Registrar a mudança de escopo e as premissas do gasto por idade — D25 a D29.
- [ ] (Depois da apresentação) Levar a montagem das tabelas por faixa etária do notebook 01 para `src/envelhecimento/features.py`.
- [ ] (Depois da apresentação) Baixar os medicamentos do SIA (grupo 06) para todos os anos, para ter uma série medida de medicamentos por idade.
- [ ] (Opcional) Quantidade de contribuintes e de benefícios do RGPS (AEPS/BEPS), para a subpergunta 2.
- [ ] (Opcional) Conferir a despesa em saúde de 2–3 UFs contra o SIOPS, para dimensionar a diferença de conceito (D05).
- [ ] (Opcional) Índice de volume do PIB das Contas Regionais no lugar do IPCA (D09).

---

## Modelo

```markdown
### Dxx · Título curto
- **Decisão:**
- **Motivo:**
- **Consequência:**
- **Data / quem:**