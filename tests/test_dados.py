"""Testes de qualidade das tabelas finais. Rodar com:  docker compose run --rm pipeline pytest -q

São os "testes técnicos obrigatórios" da proposta: chaves, cobertura, unidades e consistência.
"""
import pandas as pd
import pytest

from envelhecimento import config, dicionario

ANOS = list(range(config.PAINEL_INICIO, config.PAINEL_FIM + 1))
TABELAS = list(dicionario.TABELAS)


def ler(nome: str) -> pd.DataFrame:
    return pd.read_csv(config.PROCESSADO / f"{nome}.csv")


@pytest.fixture(scope="module")
def painel() -> pd.DataFrame:
    return ler("painel_uf_ano")


def test_chave_unica_e_painel_balanceado(painel):
    assert not painel.duplicated(["cod_uf", "ano"]).any()
    assert len(painel) == 27 * len(ANOS)
    assert sorted(painel["ano"].unique()) == ANOS
    assert set(painel["cod_uf"]) == set(config.CODIGOS_UF)


def test_nucleo_sem_ausentes(painel):
    nucleo = ["pop_total", "pct_60_mais", "razao_dep_idosos", "internacoes_60_mais", "tx_internacao_60_mais",
              "pib_pc_real", "receita_corrente_pc_real", "desp_saude_pc_real", "desp_saude_pct_receita"]
    assert painel[nucleo].notna().all().all()


def test_ausencias_sao_apenas_as_estruturais(painel):
    """Só podem faltar: dívida/RCL em 2014 (RGF começa em 2015) e variações que dependem de 2013."""
    estruturais = {"divida_pct_rcl", "cresc_desp_saude_pc_real_pct", "cresc_receita_corrente_pc_real_pct"}
    com_ausentes = set(painel.columns[painel.isna().any()])
    assert com_ausentes <= estruturais
    assert painel.loc[painel["ano"] > 2015, list(estruturais - {"divida_pct_rcl"})].notna().all().all()


def test_grupos_etarios_fecham_o_total(painel):
    soma = painel["pop_0_14"] + painel["pop_15_59"] + painel["pop_60_mais"]
    assert (soma - painel["pop_total"]).abs().max() < 1


def test_faixas_plausiveis(painel):
    assert painel["pct_60_mais"].between(3, 30).all()
    assert painel["tx_internacao_60_mais"].between(20, 400).all()
    assert painel["dependencia_transferencias_pct"].between(0, 100).all()
    assert (painel["pct_internacoes_60_mais"] > painel["pct_60_mais"]).all()  # idoso interna mais que a média
    assert (painel["pib_pc_real"] > 5_000).all()  # garante que o PIB está em reais, não em mil reais


def test_internacoes_do_painel_batem_com_a_tabela_por_faixa(painel):
    faixa = ler("internacoes_uf_ano_faixa")
    soma = faixa.groupby(["cod_uf", "ano"])["internacoes"].sum().rename("soma").reset_index()
    junto = painel.merge(soma, on=["cod_uf", "ano"], validate="one_to_one")
    assert (junto["internacoes_total"] == junto["soma"]).all()


def test_subfuncoes_somam_a_despesa_em_saude_do_painel(painel):
    sub = ler("saude_subfuncao_uf_ano")
    soma = sub.groupby(["cod_uf", "ano"])["desp_subfuncao_real"].sum().rename("soma").reset_index()
    junto = painel.merge(soma, on=["cod_uf", "ano"], validate="one_to_one")
    assert ((junto["soma"] / junto["desp_saude_real"] - 1).abs() < 1e-6).all()
    assert (sub.groupby(["cod_uf", "ano"])["pct_desp_saude"].sum() - 100).abs().max() < 1e-3


def test_gasto_sus_por_faixa_bate_com_as_internacoes():
    sus = ler("gasto_sus_uf_ano_faixa")
    faixa = ler("internacoes_uf_ano_faixa")
    chave = ["cod_uf", "ano", "faixa_etaria"]
    assert not sus.duplicated(chave).any()
    assert len(sus) == 27 * 12 * sus["ano"].nunique()   # 27 UFs x 12 faixas em cada ano
    junto = sus.merge(faixa[chave + ["valor_sih_real"]], on=chave, suffixes=("", "_ref"), validate="one_to_one")
    assert len(junto) == len(sus)
    assert (junto["valor_sih_real"] - junto["valor_sih_real_ref"]).abs().max() < 1
    assert (sus.groupby(["cod_uf", "ano"])["pct_valor_sus"].sum() - 100).abs().max() < 1e-3
    assert ler("cobertura_sia_ano")["pct_sia_identificado"].between(0, 100).all()


def test_cenario_parte_do_valor_observado(painel):
    """No ano-base o cenário tem de reproduzir o que foi observado; depois só a população muda."""
    cen = ler("cenario_demografico_uf_ano")
    assert not cen.duplicated(["cod_uf", "ano"]).any() and cen["ano"].min() == config.PAINEL_FIM
    base = cen[cen["ano"] == config.PAINEL_FIM].merge(painel[painel["ano"] == config.PAINEL_FIM],
                                                     on="cod_uf", suffixes=("", "_obs"), validate="one_to_one")
    assert (base["internacoes_cenario"] - base["internacoes_total"]).abs().max() < 1
    assert (base["internacoes_60_mais_cenario"] - base["internacoes_60_mais"]).abs().max() < 1
    assert (cen["internacoes_60_mais_cenario"] <= cen["internacoes_cenario"]).all()


def test_previdencia_e_serie_nacional_unica_por_ano():
    prev = ler("previdencia_brasil_ano")
    assert prev["ano"].is_unique and "cod_uf" not in prev.columns
    assert (prev["rgps_arrecadacao_real"] - prev["rgps_beneficios_real"] - prev["rgps_resultado_real"]).abs().max() < 1


def test_ano_base_dos_precos():
    """No ano-base o deflator vale 1: valor real = valor nominal."""
    ipca = pd.read_csv(config.INTERMEDIARIO / "ipca_anual.csv").set_index("ano")
    assert abs(ipca.loc[config.ANO_BASE_PRECOS, "deflator"] - 1) < 1e-12


@pytest.mark.parametrize("nome", TABELAS)
def test_toda_coluna_esta_no_dicionario(nome):
    descritas = set(dicionario.como_tabela()["variavel"])
    assert set(ler(nome).columns) <= descritas


def test_todo_arquivo_bruto_esta_no_manifesto():
    manifesto = set(pd.read_csv(config.MANIFESTO)["arquivo"])
    em_disco = {p.relative_to(config.BRUTO).as_posix() for p in config.BRUTO.rglob("*")
                if p.is_file() and p.name not in ("MANIFESTO.csv", "README.md")}
    assert em_disco == manifesto
