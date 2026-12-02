"""IBGE - Projeções da População, Revisão 2024 (população por idade simples, UF e ano, 2000-2070)."""
from __future__ import annotations

import pandas as pd

from .. import config
from ..utils import registrar, requisitar, salvar_csv

URL = ("https://ftp.ibge.gov.br/Projecao_da_Populacao/Projecao_da_Populacao_2024/"
       "projecoes_2024_tab1_idade_simples.xlsx")
ARQUIVO = config.BRUTO / "ibge_populacao" / "projecoes_2024_tab1_idade_simples.xlsx"
FONTE = "IBGE - Projeções da População (Revisão 2024)"


def baixar(forcar: bool = False) -> None:
    if ARQUIVO.exists() and not forcar:
        return
    ARQUIVO.parent.mkdir(parents=True, exist_ok=True)
    ARQUIVO.write_bytes(requisitar("GET", URL).content)
    registrar(ARQUIVO, FONTE, URL, "População por sexo e idade simples, Brasil/Regiões/UFs, 2000-2070")


def ler_longo() -> pd.DataFrame:
    """Lê a planilha (formato largo: um ano por coluna) e devolve formato longo."""
    # As 5 primeiras linhas são título; o cabeçalho real está na 6ª linha.
    bruto = pd.read_excel(ARQUIVO, header=5)
    bruto = bruto.rename(columns={"IDADE": "idade", "SEXO": "sexo", "CÓD.": "cod", "SIGLA": "sigla", "LOCAL": "local"})
    # Os anos vêm ora como inteiro (2000), ora como decimal (2001.0): padroniza para inteiro.
    anos = {c: int(float(c)) for c in bruto.columns if str(c).replace(".", "", 1).isdigit()}
    bruto = bruto.rename(columns=anos)
    bruto = bruto.dropna(subset=["idade", "cod"])  # descarta eventuais linhas de rodapé
    longo = bruto.melt(id_vars=["idade", "sexo", "cod", "sigla", "local"],
                       value_vars=list(anos.values()), var_name="ano", value_name="populacao")
    longo["idade"] = longo["idade"].astype(int)  # 90 representa "90 anos ou mais"
    longo["cod"] = longo["cod"].astype(int)
    longo["ano"] = longo["ano"].astype(int)
    longo["populacao"] = pd.to_numeric(longo["populacao"], errors="raise")
    return longo


def _faixa_sih(idade: pd.Series) -> pd.Series:
    limites = [-1, 0, 4, 9, 14, 19, 29, 39, 49, 59, 69, 79, 200]
    rotulos = [v[0] for v in config.FAIXAS_SIH.values()]
    return pd.cut(idade, bins=limites, labels=rotulos).astype(str)


def _grupos(df: pd.DataFrame, chaves: list[str]) -> pd.DataFrame:
    """Soma a população em grandes grupos etários."""
    def soma(mascara):
        return df[mascara].groupby(chaves)["populacao"].sum()

    return pd.DataFrame({
        "pop_total": df.groupby(chaves)["populacao"].sum(),
        "pop_0_14": soma(df["idade"] <= 14),
        "pop_15_59": soma(df["idade"].between(15, 59)),
        "pop_15_64": soma(df["idade"].between(15, 64)),
        "pop_60_mais": soma(df["idade"] >= 60),
        "pop_65_mais": soma(df["idade"] >= 65),
        "pop_80_mais": soma(df["idade"] >= 80),
    }).reset_index()


def limpar() -> dict[str, pd.DataFrame]:
    longo = ler_longo()

    # --- checagens de consistência da própria fonte
    ambos = longo[longo["sexo"] == "Ambos"]
    por_sexo = longo[longo["sexo"].isin(["Homens", "Mulheres"])].groupby(["cod", "ano", "idade"])["populacao"].sum()
    dif = (ambos.set_index(["cod", "ano", "idade"])["populacao"] - por_sexo).abs().max()
    assert dif <= 2, f"Homens + Mulheres difere de Ambos em até {dif} pessoas"

    ufs = ambos[ambos["cod"].isin(config.CODIGOS_UF)].rename(columns={"cod": "cod_uf"})
    brasil = ambos[ambos["cod"] == 0]
    assert ufs["cod_uf"].nunique() == 27, "Esperadas 27 UFs"
    desvio = (ufs.groupby("ano")["populacao"].sum() / brasil.groupby("ano")["populacao"].sum() - 1).abs().max()
    assert desvio < 1e-4, f"Soma das UFs difere do total Brasil ({desvio:.2%})"

    # --- tabela 1: UF x ano x faixa etária (as mesmas faixas do SIH/SUS, para servir de denominador)
    ufs = ufs.assign(faixa_etaria=_faixa_sih(ufs["idade"]))
    por_faixa = ufs.groupby(["cod_uf", "ano", "faixa_etaria"], as_index=False)["populacao"].sum()

    # --- tabela 2: UF x ano com grandes grupos etários; tabela 3: Brasil x ano
    por_uf = _grupos(ufs, ["cod_uf", "ano"])
    por_br = _grupos(brasil, ["ano"])
    for t in (por_uf, por_br):
        t["populacao_projetada"] = t["ano"] > config.ULTIMO_ANO_BASE_CENSITARIA

    salvar_csv(por_faixa, config.INTERMEDIARIO / "populacao_uf_ano_faixa.csv")
    salvar_csv(por_uf, config.INTERMEDIARIO / "populacao_uf_ano.csv")
    salvar_csv(por_br, config.INTERMEDIARIO / "populacao_brasil_ano.csv")
    return {"faixa": por_faixa, "uf": por_uf, "brasil": por_br}
