"""Engenharia de variáveis: junta as fontes limpas e calcula os indicadores do projeto.

Entrada : data/interim/*.csv   (uma tabela limpa por fonte)
Saída   : data/processed/*.csv (tabelas prontas para análise)

Regras gerais
  - toda taxa usa a população do IBGE como denominador (nunca a "população" que vem no SICONFI);
  - todo valor em reais termina em "_real" e está a preços médios de config.ANO_BASE_PRECOS (IPCA);
  - percentuais vão de 0 a 100 e terminam em "_pct" ou começam com "pct_".
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config
from .utils import salvar_csv

CHAVE = ["cod_uf", "ano"]


def _ler(nome: str) -> pd.DataFrame:
    return pd.read_csv(config.INTERMEDIARIO / nome)


def indicadores_demograficos(pop: pd.DataFrame) -> pd.DataFrame:
    """Recebe contagens por grupo etário e devolve os indicadores de envelhecimento."""
    d = pop.copy()
    d["pct_60_mais"] = 100 * d["pop_60_mais"] / d["pop_total"]
    d["pct_65_mais"] = 100 * d["pop_65_mais"] / d["pop_total"]
    d["pct_80_mais"] = 100 * d["pop_80_mais"] / d["pop_total"]
    # razões de dependência: quantas pessoas "dependentes" para cada 100 em idade ativa (15-59)
    d["razao_dep_idosos"] = 100 * d["pop_60_mais"] / d["pop_15_59"]
    d["razao_dep_jovens"] = 100 * d["pop_0_14"] / d["pop_15_59"]
    d["razao_dep_total"] = d["razao_dep_idosos"] + d["razao_dep_jovens"]
    # índice de envelhecimento: idosos para cada 100 crianças
    d["indice_envelhecimento"] = 100 * d["pop_60_mais"] / d["pop_0_14"]
    return d


def _deflator_anual() -> pd.DataFrame:
    return _ler("ipca_anual.csv")[["ano", "deflator"]]


# ------------------------------------------------------------------ saúde (demanda hospitalar)
def construir_internacoes_faixa() -> pd.DataFrame:
    """UF x ano x faixa etária: internações, taxas por 1.000 habitantes e valores reais (2008 em diante)."""
    sih = _ler("sih_uf_ano_faixa.csv")
    pop = _ler("populacao_uf_ano_faixa.csv")
    t = sih.merge(pop, on=["cod_uf", "ano", "faixa_etaria"], how="left", validate="one_to_one")
    assert t["populacao"].notna().all(), "Internação sem denominador populacional"
    t = t.merge(_deflator_anual(), on="ano", how="left", validate="many_to_one")
    t["valor_sih_real"] = t["valor_sih"] * t["deflator"]
    t["tx_internacao"] = 1000 * t["internacoes"] / t["populacao"]
    t["valor_medio_internacao_real"] = t["valor_sih_real"] / t["internacoes"]
    t["permanencia_media"] = t["dias_permanencia"] / t["internacoes"]
    t["tx_mortalidade_hosp"] = 100 * t["obitos_hospitalares"] / t["internacoes"]
    t["idoso"] = t["faixa_etaria"].isin(config.FAIXAS_IDOSO)
    t = config.UFS.merge(t, on="cod_uf").drop(columns=["deflator", "valor_sih"])
    return t.sort_values(["cod_uf", "ano", "faixa_etaria"]).reset_index(drop=True)


def _saude_uf_ano(faixa: pd.DataFrame) -> pd.DataFrame:
    """Resume as internações por UF e ano, separando idosos (60+) e não idosos (0-59)."""
    cols = ["internacoes", "valor_sih_real", "dias_permanencia", "obitos_hospitalares", "populacao"]
    tot = faixa.groupby(CHAVE)[cols].sum()
    ido = faixa[faixa["idoso"]].groupby(CHAVE)[cols].sum()
    nao = faixa[~faixa["idoso"]].groupby(CHAVE)[cols].sum()
    s = pd.DataFrame({
        "internacoes_total": tot["internacoes"],
        "internacoes_60_mais": ido["internacoes"],
        "pct_internacoes_60_mais": 100 * ido["internacoes"] / tot["internacoes"],
        "tx_internacao_total": 1000 * tot["internacoes"] / tot["populacao"],
        "tx_internacao_60_mais": 1000 * ido["internacoes"] / ido["populacao"],
        "tx_internacao_0_59": 1000 * nao["internacoes"] / nao["populacao"],
        "valor_sih_real": tot["valor_sih_real"],
        "valor_sih_60_mais_real": ido["valor_sih_real"],
        "pct_valor_sih_60_mais": 100 * ido["valor_sih_real"] / tot["valor_sih_real"],
        "valor_medio_internacao_60_mais_real": ido["valor_sih_real"] / ido["internacoes"],
        "permanencia_media_60_mais": ido["dias_permanencia"] / ido["internacoes"],
        "tx_mortalidade_hosp_60_mais": 100 * ido["obitos_hospitalares"] / ido["internacoes"],
    })
    s["razao_tx_internacao_idoso_nao_idoso"] = s["tx_internacao_60_mais"] / s["tx_internacao_0_59"]
    return s.reset_index()


def construir_gasto_sus_faixa() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Valor pago pelo SUS por faixa etária: internações (SIH) + atendimento ambulatorial identificado (SIA).

    É a única medida de gasto em saúde que as fontes permitem abrir por idade. Não é a despesa do
    governo estadual (SICONFI), que não tem idade: é o valor aprovado pela tabela do SUS.
    """
    defl = _deflator_anual()
    sih = _ler("sih_uf_ano_faixa.csv")[["cod_uf", "ano", "faixa_etaria", "valor_sih"]]
    sia = _ler("sia_uf_ano_faixa.csv")
    pop = _ler("populacao_uf_ano_faixa.csv")
    sih = sih[sih["ano"].isin(sia["ano"].unique())]  # o SIA cobre menos anos que o SIH
    t = sih.merge(sia, on=["cod_uf", "ano", "faixa_etaria"], how="outer", validate="one_to_one")
    t = t.merge(pop, on=["cod_uf", "ano", "faixa_etaria"], how="left", validate="one_to_one")
    t = t.merge(defl, on="ano", how="left", validate="many_to_one")
    assert t[["valor_sih", "valor_sia", "populacao"]].notna().all().all(), "SIH, SIA e população não casam"
    t["valor_sih_real"] = t["valor_sih"] * t["deflator"]
    t["valor_sia_real"] = t["valor_sia"] * t["deflator"]
    t["valor_sus_real"] = t["valor_sih_real"] + t["valor_sia_real"]
    t["valor_sus_pc_real"] = t["valor_sus_real"] / t["populacao"]
    t["pct_valor_sus"] = 100 * t["valor_sus_real"] / t.groupby(["cod_uf", "ano"])["valor_sus_real"].transform("sum")
    t["idoso"] = t["faixa_etaria"].isin(config.FAIXAS_IDOSO)
    t = config.UFS.merge(t, on="cod_uf").drop(columns=["deflator", "valor_sih", "valor_sia"])
    t = t.sort_values(["cod_uf", "ano", "faixa_etaria"]).reset_index(drop=True)

    cob = _ler("sia_cobertura_ano.csv").merge(defl, on="ano", how="left")
    cob["valor_sia_total_real"] = cob["valor_sia_total"] * cob["deflator"]
    cob["valor_sia_identificado_real"] = cob["valor_sia_identificado"] * cob["deflator"]
    cob = cob[["ano", "valor_sia_total_real", "valor_sia_identificado_real", "pct_sia_identificado"]]
    return t, cob


def construir_cenario_demografico(gasto_sus: pd.DataFrame) -> pd.DataFrame:
    """Cenário "só demografia": o que aconteceria com internações e valor pago pelo SUS se cada faixa
    etária de cada UF mantivesse a taxa de config.PAINEL_FIM e só a população mudasse, como projeta o IBGE.

    Não é previsão: isola o efeito da mudança de tamanho e de idade da população. Tecnologia, preços,
    oferta de serviços e a própria saúde dos idosos mudam e ficam de fora.
    """
    base_ano = config.PAINEL_FIM
    chave = ["cod_uf", "faixa_etaria"]
    sih = _ler("sih_uf_ano_faixa.csv")
    sih = sih.loc[sih["ano"] == base_ano, chave + ["internacoes"]]
    base = gasto_sus.loc[gasto_sus["ano"] == base_ano, chave + ["valor_sus_real", "populacao"]]
    base = base.merge(sih, on=chave, validate="one_to_one")
    base["taxa_internacao"] = base["internacoes"] / base["populacao"]
    base["valor_por_pessoa"] = base["valor_sus_real"] / base["populacao"]

    pop = _ler("populacao_uf_ano_faixa.csv")
    pop = pop[pop["ano"].between(base_ano, 2060)]
    c = pop.merge(base[chave + ["taxa_internacao", "valor_por_pessoa"]], on=chave, validate="many_to_one")
    c["internacoes_cenario"] = c["taxa_internacao"] * c["populacao"]
    c["valor_sus_cenario_real"] = c["valor_por_pessoa"] * c["populacao"]
    idoso = c["faixa_etaria"].isin(config.FAIXAS_IDOSO)
    ativa = c["faixa_etaria"].isin(["15-19", "20-29", "30-39", "40-49", "50-59"])  # idade de trabalhar
    saida = pd.DataFrame({
        "pop_total": c.groupby(CHAVE)["populacao"].sum(),
        "pop_15_59": c[ativa].groupby(CHAVE)["populacao"].sum(),
        "pop_60_mais": c[idoso].groupby(CHAVE)["populacao"].sum(),
        "internacoes_cenario": c.groupby(CHAVE)["internacoes_cenario"].sum(),
        "internacoes_60_mais_cenario": c[idoso].groupby(CHAVE)["internacoes_cenario"].sum(),
        "valor_sus_cenario_real": c.groupby(CHAVE)["valor_sus_cenario_real"].sum(),
        "valor_sus_60_mais_cenario_real": c[idoso].groupby(CHAVE)["valor_sus_cenario_real"].sum(),
    }).reset_index()
    return config.UFS.merge(saida, on="cod_uf").sort_values(CHAVE).reset_index(drop=True)


def construir_saude_subfuncao() -> pd.DataFrame:
    """Composição da despesa estadual em saúde por subfunção (UF x ano x subfunção)."""
    s = _ler("saude_subfuncao_uf_ano.csv").merge(_deflator_anual(), on="ano", how="left", validate="many_to_one")
    pop = _ler("populacao_uf_ano.csv")[CHAVE + ["pop_total"]]
    s = s.merge(pop, on=CHAVE, how="left", validate="many_to_one")
    s["desp_subfuncao_real"] = s["desp_subfuncao"] * s["deflator"]
    s["desp_subfuncao_pc_real"] = s["desp_subfuncao_real"] / s["pop_total"]
    s["pct_desp_saude"] = 100 * s["desp_subfuncao_real"] / s.groupby(CHAVE)["desp_subfuncao_real"].transform("sum")
    s = config.UFS.merge(s, on="cod_uf").drop(columns=["deflator", "desp_subfuncao", "pop_total"])
    return s.sort_values(CHAVE + ["subfuncao"]).reset_index(drop=True)


# ------------------------------------------------------------------ demografia
def construir_demografia() -> tuple[pd.DataFrame, pd.DataFrame]:
    uf = indicadores_demograficos(_ler("populacao_uf_ano.csv"))
    uf = config.UFS.merge(uf, on="cod_uf").sort_values(CHAVE).reset_index(drop=True)
    br = indicadores_demograficos(_ler("populacao_brasil_ano.csv")).sort_values("ano").reset_index(drop=True)
    return uf, br


# ------------------------------------------------------------------ painel UF x ano
def construir_painel(demografia: pd.DataFrame, faixa: pd.DataFrame) -> pd.DataFrame:
    defl = _deflator_anual()
    fiscal = _ler("fiscal_uf_ano.csv").merge(defl, on="ano", how="left")
    pib = _ler("pib_uf_ano.csv").merge(defl, on="ano", how="left")
    saude = _saude_uf_ano(faixa)

    # --- economia: PIB em reais do ano-base
    pib["pib_real"] = pib["pib_nominal"] * pib["deflator"]
    pib = pib[CHAVE + ["pib_real"]]

    # --- fiscal: converte para reais do ano-base
    monetarias = [c for c in fiscal.columns if c not in CHAVE + ["deflator"]]
    for c in monetarias:
        fiscal[c + "_real"] = fiscal[c] * fiscal["deflator"]
    # Estágio da despesa: usamos a EMPENHADA como principal (ver docs/decisoes.md); a liquidada fica para sensibilidade.
    fiscal = fiscal.rename(columns={
        "desp_saude_empenhada_real": "desp_saude_real",
        "desp_previdencia_estadual_empenhada_real": "desp_previdencia_estadual_real",
    })
    fiscal["dependencia_transferencias_pct"] = 100 * fiscal["transferencias_correntes_bruta"] / fiscal["receita_corrente_bruta"]
    fiscal["divida_pct_rcl"] = 100 * fiscal["divida_consolidada_liquida"] / fiscal["receita_corrente_liquida"]
    fiscal = fiscal[CHAVE + ["receita_corrente_real", "receita_tributaria_bruta_real", "desp_saude_real",
                             "desp_saude_liquidada_real", "desp_previdencia_estadual_real",
                             "dependencia_transferencias_pct", "divida_pct_rcl"]]

    # --- junta tudo. Base = demografia (27 UFs x todos os anos); o resto entra por LEFT JOIN,
    #     de modo que nenhuma UF-ano some em silêncio: o que faltar aparece como ausente.
    grade = demografia[demografia["ano"].between(config.PAINEL_INICIO - 1, config.PAINEL_FIM)]
    p = grade.merge(saude, on=CHAVE, how="left", validate="one_to_one")
    p = p.merge(pib, on=CHAVE, how="left", validate="one_to_one")
    p = p.merge(fiscal, on=CHAVE, how="left", validate="one_to_one")

    # --- indicadores per capita e de esforço
    p["pib_pc_real"] = p["pib_real"] / p["pop_total"]
    p["receita_corrente_pc_real"] = p["receita_corrente_real"] / p["pop_total"]
    p["receita_tributaria_pc_real"] = p["receita_tributaria_bruta_real"] / p["pop_total"]
    p["desp_saude_pc_real"] = p["desp_saude_real"] / p["pop_total"]
    p["desp_saude_liquidada_pc_real"] = p["desp_saude_liquidada_real"] / p["pop_total"]
    p["desp_saude_por_idoso_real"] = p["desp_saude_real"] / p["pop_60_mais"]
    p["desp_saude_pct_receita"] = 100 * p["desp_saude_real"] / p["receita_corrente_real"]
    p["desp_saude_pct_pib"] = 100 * p["desp_saude_real"] / p["pib_real"]
    p["desp_previdencia_estadual_pc_real"] = p["desp_previdencia_estadual_real"] / p["pop_total"]
    p["desp_previdencia_estadual_pct_receita"] = 100 * p["desp_previdencia_estadual_real"] / p["receita_corrente_real"]
    p["valor_sih_pc_real"] = p["valor_sih_real"] / p["pop_total"]

    # --- variações anuais (precisam do ano anterior da MESMA UF; por isso a grade começa um ano antes)
    p = p.sort_values(CHAVE)
    for origem, destino in (("pib_real", "cresc_pib_real_pct"), ("pib_pc_real", "cresc_pib_pc_real_pct"),
                            ("desp_saude_pc_real", "cresc_desp_saude_pc_real_pct"),
                            ("receita_corrente_pc_real", "cresc_receita_corrente_pc_real_pct")):
        p[destino] = 100 * (p[origem] / p.groupby("cod_uf")[origem].shift(1) - 1)
    p["var_pct_60_mais_pp"] = p["pct_60_mais"] - p.groupby("cod_uf")["pct_60_mais"].shift(1)

    p = p[p["ano"].between(config.PAINEL_INICIO, config.PAINEL_FIM)]
    p = p.drop(columns=["populacao_projetada", "pop_15_64", "receita_tributaria_bruta_real", "desp_saude_liquidada_real"])
    p = p.replace([np.inf, -np.inf], np.nan)
    assert not p.duplicated(CHAVE).any()
    assert len(p) == 27 * (config.PAINEL_FIM - config.PAINEL_INICIO + 1)
    return p.reset_index(drop=True)


VARIAVEIS_PERFIL = [
    "pct_60_mais", "razao_dep_idosos", "tx_internacao_60_mais", "valor_medio_internacao_60_mais_real",
    "desp_saude_pc_real", "desp_saude_pct_receita", "pib_pc_real", "receita_corrente_pc_real",
    "dependencia_transferencias_pct", "divida_pct_rcl", "desp_previdencia_estadual_pct_receita",
]


def construir_perfil(painel: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por UF: média dos indicadores nos anos de config.PERFIL_ANOS (entrada do agrupamento)."""
    recorte = painel[painel["ano"].isin(config.PERFIL_ANOS)]
    perfil = recorte.groupby("cod_uf")[VARIAVEIS_PERFIL + ["pop_total"]].mean().reset_index()
    perfil = config.UFS.merge(perfil, on="cod_uf")
    perfil.insert(4, "periodo", f"{min(config.PERFIL_ANOS)}-{max(config.PERFIL_ANOS)}")
    return perfil


# ------------------------------------------------------------------ previdência (série nacional)
def construir_previdencia(demografia_br: pd.DataFrame) -> pd.DataFrame:
    mensal = _ler("rgps_mensal.csv").merge(_ler("ipca_mensal.csv")[["ano", "mes", "deflator"]],
                                           on=["ano", "mes"], how="left", validate="one_to_one")
    valores = ["rgps_arrecadacao", "rgps_beneficios", "rgps_resultado", "bpc_loas"]
    for c in valores:
        # cada mês é corrigido pelo IPCA do próprio mês antes de somar o ano (mais preciso que corrigir o total anual)
        mensal[c + "_real"] = mensal[c] * mensal["deflator"]
    anual = mensal.groupby("ano").agg(meses=("mes", "count"),
                                      **{c: (c, "sum") for c in valores},
                                      **{c + "_real": (c + "_real", "sum") for c in valores}).reset_index()
    anual = anual[anual["meses"] == 12].drop(columns="meses")  # descarta o ano corrente, ainda incompleto

    anual = anual.merge(_ler("pib_brasil_ano.csv"), on="ano", how="left", validate="one_to_one")
    for c in ("rgps_arrecadacao", "rgps_beneficios", "rgps_resultado", "bpc_loas"):
        anual[c + "_pct_pib"] = 100 * anual[c] / anual["pib_brasil_nominal"]
    anual["rgps_cobertura_pct"] = 100 * anual["rgps_arrecadacao"] / anual["rgps_beneficios"]

    demo = demografia_br[["ano", "pop_total", "pop_15_59", "pop_60_mais", "pct_60_mais", "razao_dep_idosos"]]
    anual = anual.merge(demo, on="ano", how="left", validate="one_to_one")
    anual["rgps_beneficios_real_por_idoso"] = anual["rgps_beneficios_real"] / anual["pop_60_mais"]
    for c in ("rgps_arrecadacao_real", "rgps_beneficios_real"):
        anual["cresc_" + c + "_pct"] = 100 * anual[c].pct_change()
    # marcadores de contexto institucional (para leitura dos gráficos, não para "explicar" o resultado)
    anual["pos_reforma_2019"] = anual["ano"] >= 2020   # EC 103, promulgada em nov/2019
    anual["pandemia"] = anual["ano"].isin([2020, 2021])
    return anual.drop(columns=["rgps_arrecadacao", "rgps_beneficios", "rgps_resultado", "bpc_loas"])


def construir() -> dict[str, pd.DataFrame]:
    demografia_uf, demografia_br = construir_demografia()
    faixa = construir_internacoes_faixa()
    painel = construir_painel(demografia_uf, faixa)
    perfil = construir_perfil(painel)
    previdencia = construir_previdencia(demografia_br)
    gasto_sus, cobertura_sia = construir_gasto_sus_faixa()
    subfuncoes = construir_saude_subfuncao()
    cenario = construir_cenario_demografico(gasto_sus)

    saidas = {
        "painel_uf_ano": painel,
        "perfil_uf": perfil,
        "demografia_uf_ano": demografia_uf,
        "demografia_brasil_ano": demografia_br,
        "internacoes_uf_ano_faixa": faixa,
        "previdencia_brasil_ano": previdencia,
        "gasto_sus_uf_ano_faixa": gasto_sus,
        "cobertura_sia_ano": cobertura_sia,
        "saude_subfuncao_uf_ano": subfuncoes,
        "cenario_demografico_uf_ano": cenario,
    }
    for nome, tabela in saidas.items():
        salvar_csv(tabela, config.PROCESSADO / f"{nome}.csv")
    return saidas
