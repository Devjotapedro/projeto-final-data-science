"""Dicionário de dados: definição, unidade, fonte, cálculo e limitações de cada variável.

É a "regra de ouro" da proposta: nenhuma coluna entra nas tabelas finais sem estar descrita aqui
(o teste tests/test_dados.py falha se faltar alguma).
"""
from __future__ import annotations

import pandas as pd

from . import config

B = config.ANO_BASE_PRECOS
IBGE_POP = "IBGE, Projeções da População (Rev. 2024)"
SIH = "DATASUS, SIH/SUS (TABNET, por residência)"
SIH_POP = "DATASUS SIH/SUS + IBGE Projeções"
SIA = "DATASUS, SIA/SUS (TABNET, por residência)"
L_SIA = "Ambulatório: só registros com paciente identificado (APAC e BPA-I); o boletim consolidado fica de fora."
L_CEN = "Cenário, não previsão: só a população muda; taxas, preços, tecnologia e oferta de serviços ficam fixos."
L_SUB ="A classificação por subfunção varia entre estados (alguns lançam a folha em Administração geral) e mudou em 2018."
DCA = "Tesouro, SICONFI (DCA)"
RGF = "Tesouro, SICONFI (RGF Anexo 02)"
PIB = "IBGE, Contas Regionais (SIDRA 5938)"
RTN = "Tesouro, Resultado do Tesouro Nacional"
IPCA = f"deflacionado pelo IPCA para reais de {B}"
L_AIH = "Conta internações (AIH), não pessoas; só rede SUS; ano de processamento."
L_VALOR = "Valor aprovado na tabela SUS, não o custo real; não é o gasto total com saúde."
L_GOV = "Só o governo estadual (não soma municípios nem União). Despesa empenhada."
L_PIB = "Deflacionado pelo IPCA (índice de preços ao consumidor), não pelo deflator do PIB de cada UF."

# (variável, definição, unidade, fonte, cálculo, limitações)
VARIAVEIS = [
    # ---- identificação
    ("cod_uf", "Código IBGE da unidade da federação", "código (2 dígitos)", "IBGE", "-", "-"),
    ("sigla_uf", "Sigla da UF", "texto", "IBGE", "-", "-"),
    ("nome_uf", "Nome da UF", "texto", "IBGE", "-", "-"),
    ("regiao", "Grande região", "texto", "IBGE", "-", "-"),
    ("ano", "Ano de referência", "ano", "-", "-", "No SIH é o ano de processamento; nas finanças, o exercício."),
    ("periodo", "Anos usados na média do perfil estadual", "texto", "-", "-", "-"),
    ("faixa_etaria", "Faixa etária (padrão 'Faixa Etária 1' do TABNET)", "texto", SIH, "-", "Faixas decenais a partir dos 20 anos."),
    ("idoso", "Indica se a faixa etária é de 60 anos ou mais", "verdadeiro/falso", "-", "faixa em {60-69, 70-79, 80+}", "-"),
    ("populacao_projetada", "Indica ano posterior ao Censo 2022 (população projetada, não estimada com base censitária)", "verdadeiro/falso", IBGE_POP, f"ano > {config.ULTIMO_ANO_BASE_CENSITARIA}", "Toda a série é estimativa do IBGE; a marca separa o trecho que depende só de hipóteses."),
    # ---- demografia
    ("populacao", "População residente na faixa etária", "pessoas", IBGE_POP, "soma das idades simples da faixa", "Estimativa em 1º de julho."),
    ("pop_total", "População residente total", "pessoas", IBGE_POP, "soma de todas as idades", "Estimativa/projeção, não contagem."),
    ("pop_0_14", "População de 0 a 14 anos", "pessoas", IBGE_POP, "soma das idades 0-14", "-"),
    ("pop_15_59", "População de 15 a 59 anos (idade ativa, coerente com idoso = 60+)", "pessoas", IBGE_POP, "soma das idades 15-59", "-"),
    ("pop_15_64", "População de 15 a 64 anos (idade ativa no padrão internacional)", "pessoas", IBGE_POP, "soma das idades 15-64", "-"),
    ("pop_60_mais", "População de 60 anos ou mais (pessoas idosas)", "pessoas", IBGE_POP, "soma das idades 60 a 90+", "-"),
    ("pop_65_mais", "População de 65 anos ou mais", "pessoas", IBGE_POP, "soma das idades 65 a 90+", "Só para comparação internacional; o projeto usa 60+."),
    ("pop_80_mais", "População de 80 anos ou mais", "pessoas", IBGE_POP, "soma das idades 80 a 90+", "-"),
    ("pct_60_mais", "Participação de idosos (60+) na população", "%", IBGE_POP, "100 x pop_60_mais / pop_total", "-"),
    ("pct_65_mais", "Participação de pessoas de 65+ na população", "%", IBGE_POP, "100 x pop_65_mais / pop_total", "-"),
    ("pct_80_mais", "Participação de pessoas de 80+ na população", "%", IBGE_POP, "100 x pop_80_mais / pop_total", "-"),
    ("razao_dep_idosos", "Razão de dependência de idosos", "idosos por 100 pessoas de 15-59", IBGE_POP, "100 x pop_60_mais / pop_15_59", "Indicador demográfico: nem todo idoso é dependente, nem todo adulto trabalha."),
    ("razao_dep_jovens", "Razão de dependência de jovens", "crianças por 100 pessoas de 15-59", IBGE_POP, "100 x pop_0_14 / pop_15_59", "-"),
    ("razao_dep_total", "Razão de dependência total", "dependentes por 100 pessoas de 15-59", IBGE_POP, "razao_dep_idosos + razao_dep_jovens", "-"),
    ("indice_envelhecimento", "Índice de envelhecimento", "idosos por 100 crianças", IBGE_POP, "100 x pop_60_mais / pop_0_14", "-"),
    ("var_pct_60_mais_pp", "Variação anual da participação de idosos", "pontos percentuais", IBGE_POP, "pct_60_mais(ano) - pct_60_mais(ano-1)", "-"),
    # ---- saúde: demanda hospitalar
    ("internacoes", "Internações hospitalares no SUS", "internações", SIH, "contagem de AIH aprovadas", L_AIH),
    ("dias_permanencia", "Total de dias de internação", "dias", SIH, "soma", L_AIH),
    ("obitos_hospitalares", "Internações que terminaram em óbito", "óbitos", SIH, "contagem", "Óbitos durante a internação no SUS, não a mortalidade da população."),
    ("valor_sih_real", "Valor total aprovado das internações", f"R$ de {B}", SIH, f"valor total {IPCA}", L_VALOR),
    ("tx_internacao", "Taxa de internação da faixa etária", "internações por 1.000 hab.", SIH_POP, "1000 x internacoes / populacao", L_AIH),
    ("valor_medio_internacao_real", "Valor médio aprovado por internação", f"R$ de {B} por internação", SIH, "valor_sih_real / internacoes", L_VALOR),
    ("permanencia_media", "Duração média da internação", "dias", SIH, "dias_permanencia / internacoes", "-"),
    ("tx_mortalidade_hosp", "Taxa de mortalidade hospitalar", "% das internações", SIH, "100 x obitos_hospitalares / internacoes", "Depende do perfil dos casos atendidos."),
    ("internacoes_total", "Internações no SUS, todas as idades", "internações", SIH, "soma das faixas", L_AIH),
    ("internacoes_60_mais", "Internações de pessoas de 60+", "internações", SIH, "soma das faixas 60-69, 70-79, 80+", L_AIH),
    ("pct_internacoes_60_mais", "Parcela das internações que é de idosos", "%", SIH, "100 x internacoes_60_mais / internacoes_total", "-"),
    ("tx_internacao_total", "Taxa de internação geral", "internações por 1.000 hab.", SIH_POP, "1000 x internacoes_total / pop_total", L_AIH),
    ("tx_internacao_60_mais", "Taxa de internação de idosos", "internações por 1.000 idosos", SIH_POP, "1000 x internacoes_60_mais / pop_60_mais", L_AIH),
    ("tx_internacao_0_59", "Taxa de internação de não idosos", "internações por 1.000 hab. de 0-59", SIH_POP, "1000 x internações 0-59 / população 0-59", L_AIH),
    ("razao_tx_internacao_idoso_nao_idoso", "Quantas vezes o idoso interna mais que o não idoso", "razão", SIH_POP, "tx_internacao_60_mais / tx_internacao_0_59", "-"),
    ("valor_sih_60_mais_real", "Valor aprovado das internações de idosos", f"R$ de {B}", SIH, IPCA, L_VALOR),
    ("pct_valor_sih_60_mais", "Parcela do valor das internações que é de idosos", "%", SIH, "100 x valor_sih_60_mais_real / valor_sih_real", "-"),
    ("valor_medio_internacao_60_mais_real", "Valor médio aprovado por internação de idoso", f"R$ de {B} por internação", SIH, "valor_sih_60_mais_real / internacoes_60_mais", L_VALOR),
    ("permanencia_media_60_mais", "Duração média da internação de idosos", "dias", SIH, "dias de permanência 60+ / internacoes_60_mais", "-"),
    ("tx_mortalidade_hosp_60_mais", "Mortalidade hospitalar de idosos", "% das internações", SIH, "100 x óbitos 60+ / internacoes_60_mais", "-"),
    ("valor_sih_pc_real", "Valor aprovado de internações por habitante", f"R$ de {B} por hab.", SIH_POP, "valor_sih_real / pop_total", L_VALOR),
    # ---- saúde: valor pago pelo SUS por idade (internações + ambulatório)
    ("valor_sia_real", "Valor aprovado da produção ambulatorial do SUS com paciente identificado", f"R$ de {B}", SIA, f"valor aprovado {IPCA}", L_SIA),
    ("valor_sus_real", "Valor pago pelo SUS: internações mais ambulatório identificado", f"R$ de {B}", SIH + " + SIA/SUS", "valor_sih_real + valor_sia_real", L_SIA + " " + L_VALOR),
    ("valor_sus_pc_real", "Valor pago pelo SUS por habitante da faixa etária", f"R$ de {B} por hab. da faixa", SIH + " + SIA/SUS + IBGE", "valor_sus_real / populacao", L_SIA + " Não é o gasto total em saúde por pessoa."),
    ("pct_valor_sus", "Parcela do valor pago pelo SUS na UF e no ano que coube à faixa etária", "%", SIH + " + SIA/SUS", "100 x valor_sus_real / soma das faixas", L_SIA),
    ("valor_sia_total_real", "Valor ambulatorial total do SUS no país, com ou sem paciente identificado", f"R$ de {B}", SIA, f"soma de todas as linhas e colunas, {IPCA}", "Inclui o boletim consolidado (BPA-C), sem idade nem residência."),
    ("valor_sia_identificado_real", "Valor ambulatorial com UF de residência e idade conhecidas", f"R$ de {B}", SIA, f"soma das 27 UFs e das faixas com idade, {IPCA}", "É a parte que entra na análise por idade."),
    ("pct_sia_identificado", "Cobertura: parcela do valor ambulatorial que tem UF e idade", "%", SIA, "100 x identificado / total", "Varia entre anos; conferir antes de comparar períodos."),
    # ---- cenário "só demografia"
    ("internacoes_cenario", f"Internações no cenário em que cada faixa etária mantém a taxa de {config.PAINEL_FIM}", "internações", SIH_POP, f"taxa de internação de {config.PAINEL_FIM} por UF e faixa x população projetada", L_CEN),
    ("internacoes_60_mais_cenario", "Idem, só pessoas de 60+", "internações", SIH_POP, "soma das faixas 60-69, 70-79 e 80+", L_CEN),
    ("valor_sus_cenario_real", f"Valor pago pelo SUS no cenário em que cada faixa etária mantém o valor por pessoa de {config.PAINEL_FIM}", f"R$ de {B}", SIH + " + SIA/SUS + IBGE", f"valor por pessoa de {config.PAINEL_FIM} por UF e faixa x população projetada", L_CEN + " " + L_SIA),
    ("valor_sus_60_mais_cenario_real", "Idem, só pessoas de 60+", f"R$ de {B}", SIH + " + SIA/SUS + IBGE", "soma das faixas 60-69, 70-79 e 80+", L_CEN),
    # ---- saúde: composição da despesa estadual
    ("subfuncao", "Subfunção da despesa em saúde (grupo de contas da função 10)", "texto", DCA + " Anexo I-E", "agrupamento das contas 10.xxx", L_SUB),
    ("desp_subfuncao_real", "Despesa do governo estadual na subfunção", f"R$ de {B}", DCA + " Anexo I-E", f"despesa empenhada {IPCA}", L_GOV + " " + L_SUB),
    ("desp_subfuncao_pc_real", "Despesa na subfunção por habitante", f"R$ de {B} por hab.", DCA, "desp_subfuncao_real / pop_total", L_SUB),
    ("pct_desp_saude", "Parcela da despesa estadual em saúde que foi para a subfunção", "% da função Saúde", DCA, "100 x desp_subfuncao_real / soma das subfunções", L_SUB),
    # ---- economia
    ("pib_real", "Produto Interno Bruto da UF", f"R$ de {B}", PIB, f"PIB a preços correntes {IPCA}", L_PIB),
    ("pib_pc_real", "PIB por habitante", f"R$ de {B} por hab.", PIB + " + IBGE Projeções", "pib_real / pop_total", L_PIB),
    ("cresc_pib_real_pct", "Variação anual do PIB em reais constantes (poder de compra do PIB)", "% ao ano", PIB, "100 x (pib_real / pib_real do ano anterior - 1)", L_PIB + " NÃO é o crescimento em volume: em anos de alta de commodities (2020-2021) fica acima dele."),
    ("cresc_pib_pc_real_pct", "Variação anual do PIB por habitante em reais constantes", "% ao ano", PIB, "idem, com pib_pc_real", L_PIB + " Mesma ressalva de cresc_pib_real_pct."),
    # ---- finanças estaduais
    ("receita_corrente_real", "Receita corrente do governo estadual, já sem as deduções (repasses aos municípios, FUNDEB)", f"R$ de {B}", DCA + " Anexo I-C", f"(receitas brutas - deduções) {IPCA}", "Só o governo estadual. Não é a RCL oficial da LRF."),
    ("receita_corrente_pc_real", "Receita corrente por habitante", f"R$ de {B} por hab.", DCA, "receita_corrente_real / pop_total", "Só o governo estadual."),
    ("receita_tributaria_pc_real", "Receita de impostos, taxas e contribuições de melhoria por habitante (bruta)", f"R$ de {B} por hab.", DCA + " Anexo I-C", "receita tributária bruta real / pop_total", "Plano de contas mudou em 2018; contas casadas pelo código."),
    ("cresc_receita_corrente_pc_real_pct", "Crescimento real da receita corrente por habitante", "% ao ano", DCA, "variação sobre o ano anterior", "Ausente em 2014 (não há 2013 na API)."),
    ("dependencia_transferencias_pct", "Dependência de transferências", "% da receita corrente bruta", DCA + " Anexo I-C", "100 x transferências correntes / receita corrente bruta", "Inclui todas as transferências correntes (União, convênios etc.)."),
    ("divida_pct_rcl", "Dívida consolidada líquida sobre receita corrente líquida", "% da RCL", RGF, "100 x DCL / RCL, posição do 3º quadrimestre", "Ausente em 2014 (RGF disponível na API a partir de 2015) e no AP em 2017 (linha ausente na fonte). Pode ser negativa."),
    ("desp_saude_real", "Despesa do governo estadual na função Saúde", f"R$ de {B}", DCA + " Anexo I-E", f"função 10, empenhada, {IPCA}", L_GOV + " Não separa quanto foi gasto com idosos."),
    ("desp_saude_pc_real", "Despesa estadual em saúde por habitante", f"R$ de {B} por hab.", DCA, "desp_saude_real / pop_total", L_GOV),
    ("desp_saude_liquidada_pc_real", "Idem, usando a despesa liquidada (para análise de sensibilidade)", f"R$ de {B} por hab.", DCA, "função 10 liquidada real / pop_total", "Só o governo estadual."),
    ("desp_saude_por_idoso_real", "Despesa estadual em saúde dividida pelo número de idosos", f"R$ de {B} por idoso", DCA, "desp_saude_real / pop_60_mais", "Indicador de alocação agregada: NÃO é o gasto com cada idoso."),
    ("desp_saude_pct_receita", "Esforço em saúde: parcela da receita corrente gasta na função Saúde", "% da receita corrente", DCA, "100 x desp_saude_real / receita_corrente_real", "Não é o percentual constitucional de ASPS (base de cálculo diferente)."),
    ("desp_saude_pct_pib", "Despesa estadual em saúde como parcela do PIB da UF", "% do PIB", DCA + " + " + PIB, "100 x desp_saude_real / pib_real", L_GOV),
    ("cresc_desp_saude_pc_real_pct", "Crescimento real da despesa em saúde por habitante", "% ao ano", DCA, "variação sobre o ano anterior", "Ausente em 2014 (não há 2013 na API)."),
    ("desp_previdencia_estadual_real", "Despesa do governo estadual na função Previdência Social (servidores estaduais)", f"R$ de {B}", DCA + " Anexo I-E", f"função 09, empenhada, {IPCA}", "É a previdência dos servidores do estado (RPPS), não o INSS. Série com quebras de classificação contábil (PR e AL em 2016, entre outros): não comparar ao longo do tempo."),
    ("desp_previdencia_estadual_pc_real", "Idem, por habitante", f"R$ de {B} por hab.", DCA, "desp_previdencia_estadual_real / pop_total", "Idem."),
    ("desp_previdencia_estadual_pct_receita", "Peso da previdência estadual na receita corrente", "% da receita corrente", DCA, "100 x desp_previdencia_estadual_real / receita_corrente_real", "Classificação por função varia entre estados; comparar com cautela."),
    # ---- previdência nacional
    ("rgps_arrecadacao_real", "Arrecadação líquida para o RGPS (INSS)", f"R$ de {B}", RTN, "soma dos 12 meses, cada um corrigido pelo IPCA do mês", "Série nacional. Regras e desonerações mudam ao longo do tempo."),
    ("rgps_beneficios_real", "Benefícios previdenciários pagos pelo RGPS", f"R$ de {B}", RTN, "idem", "Inclui aposentadorias, pensões e auxílios; não inclui BPC."),
    ("rgps_resultado_real", "Resultado do RGPS (negativo = déficit)", f"R$ de {B}", RTN, "arrecadação - benefícios", "Conceito de caixa do Tesouro."),
    ("bpc_loas_real", "Benefício de Prestação Continuada (idosos de baixa renda e pessoas com deficiência) e RMV", f"R$ de {B}", RTN, "soma dos 12 meses corrigidos", "É assistência social, não previdência; inclui pessoas com deficiência de qualquer idade."),
    ("pib_brasil_nominal", "PIB do Brasil a preços correntes", "R$ correntes", "Banco Central, SGS 1207", "-", "Usado só como denominador das razões % do PIB."),
    ("rgps_arrecadacao_pct_pib", "Arrecadação do RGPS como parcela do PIB", "% do PIB", RTN + " + BCB", "100 x valor nominal / PIB nominal", "-"),
    ("rgps_beneficios_pct_pib", "Benefícios do RGPS como parcela do PIB", "% do PIB", RTN + " + BCB", "idem", "-"),
    ("rgps_resultado_pct_pib", "Resultado do RGPS como parcela do PIB", "% do PIB", RTN + " + BCB", "idem", "-"),
    ("bpc_loas_pct_pib", "BPC/RMV como parcela do PIB", "% do PIB", RTN + " + BCB", "idem", "-"),
    ("rgps_cobertura_pct", "Quanto da despesa com benefícios é coberto pela arrecadação", "%", RTN, "100 x arrecadação / benefícios", "-"),
    ("rgps_beneficios_real_por_idoso", "Benefícios do RGPS divididos pela população de 60+", f"R$ de {B} por idoso", RTN + " + IBGE", "rgps_beneficios_real / pop_60_mais", "Indicador agregado: nem todo benefício vai para idosos e nem todo idoso recebe."),
    ("cresc_rgps_arrecadacao_real_pct", "Crescimento real da arrecadação do RGPS", "% ao ano", RTN, "variação sobre o ano anterior", "-"),
    ("cresc_rgps_beneficios_real_pct", "Crescimento real dos benefícios do RGPS", "% ao ano", RTN, "variação sobre o ano anterior", "-"),
    ("pos_reforma_2019", "Ano posterior à Reforma da Previdência (EC 103/2019)", "verdadeiro/falso", "-", "ano >= 2020", "Marcador de contexto; os efeitos da reforma são graduais."),
    ("pandemia", "Ano de pandemia de COVID-19", "verdadeiro/falso", "-", "ano em {2020, 2021}", "Marcador de contexto."),
]

TABELAS = {
    "painel_uf_ano": ("Tabela principal. Uma linha por UF e ano.", f"27 UFs x {config.PAINEL_INICIO}-{config.PAINEL_FIM}"),
    "perfil_uf": ("Uma linha por UF: média dos indicadores em 3 anos. Entrada do agrupamento.", f"27 UFs, média {min(config.PERFIL_ANOS)}-{max(config.PERFIL_ANOS)}"),
    "demografia_uf_ano": ("Estrutura etária por UF e ano, incluindo as projeções.", "27 UFs x 2000-2070"),
    "demografia_brasil_ano": ("Estrutura etária do Brasil por ano, incluindo as projeções.", "Brasil x 2000-2070"),
    "internacoes_uf_ano_faixa": ("Internações do SUS por UF de residência, ano e faixa etária.", "27 UFs x 2008-2025 x 12 faixas"),
    "previdencia_brasil_ano": ("Contas do RGPS e contexto demográfico. Série NACIONAL (não existe por UF).", "Brasil x 1997-2025"),
    "gasto_sus_uf_ano_faixa": ("Valor pago pelo SUS por UF de residência, ano e faixa etária: internações e ambulatório identificado.", "27 UFs x 2014-2025 x 12 faixas"),
    "cobertura_sia_ano": ("Quanto do valor ambulatorial do SUS tem UF e idade conhecidas, ano a ano.", "Brasil x 2014-2025"),
    "cenario_demografico_uf_ano": (f"Cenário 'só demografia': internações e valor pago pelo SUS se as taxas de {config.PAINEL_FIM} se mantivessem e só a população mudasse.", f"27 UFs x {config.PAINEL_FIM}-2060"),
    "saude_subfuncao_uf_ano": ("Composição da despesa estadual em saúde por subfunção.", "27 UFs x 2014-2025 x até 7 subfunções"),
}

COLUNAS = ["variavel", "definicao", "unidade", "fonte", "calculo", "limitacoes"]


def como_tabela() -> pd.DataFrame:
    return pd.DataFrame(VARIAVEIS, columns=COLUNAS)


def exportar(tabelas: dict[str, pd.DataFrame]) -> None:
    """Grava o dicionário em CSV (data/processed) e em Markdown (docs), uma seção por tabela."""
    dic = como_tabela().set_index("variavel")
    linhas_csv, md = [], ["# Dicionário de dados", "",
                          "Gerado automaticamente por `src/envelhecimento/dicionario.py` - não edite à mão.", "",
                          f"Valores em reais estão a preços médios de **{B}** (corrigidos pelo IPCA). "
                          "Idoso = **60 anos ou mais**.", ""]
    for nome, tabela in tabelas.items():
        descricao, cobertura = TABELAS[nome]
        md += [f"## `data/processed/{nome}.csv`", "", f"{descricao}  ", f"**Cobertura:** {cobertura} - "
               f"**{len(tabela):,} linhas, {tabela.shape[1]} colunas.**", "",
               "| Variável | Definição | Unidade | Fonte | Cálculo | Limitações |", "|---|---|---|---|---|---|"]
        for col in tabela.columns:
            if col not in dic.index:
                raise KeyError(f"Coluna '{col}' de {nome} não está no dicionário de dados")
            d = dic.loc[col]
            md.append(f"| `{col}` | {d.definicao} | {d.unidade} | {d.fonte} | {d.calculo} | {d.limitacoes} |")
            linhas_csv.append({"tabela": nome, "variavel": col, **d.to_dict(), "cobertura": cobertura})
        md.append("")
    (config.DOCS / "dicionario_de_dados.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    pd.DataFrame(linhas_csv).to_csv(config.PROCESSADO / "dicionario_de_dados.csv", index=False)
    print("  -> docs/dicionario_de_dados.md e data/processed/dicionario_de_dados.csv")
