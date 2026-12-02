"""Validação: confere chaves, cobertura, ausências, totais e valores extremos.

Gera docs/relatorio_qualidade.md. Nada é removido ou corrigido aqui: o relatório só APONTA.
Decidir o que fazer com cada caso é tarefa da análise (e deve ser registrada em docs/decisoes.md).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config

CHAVE = ["cod_uf", "ano"]

# indicadores em que procuramos valores extremos e saltos de um ano para o outro
INDICADORES = [
    "pct_60_mais", "tx_internacao_60_mais", "valor_medio_internacao_60_mais_real", "permanencia_media_60_mais",
    "pib_pc_real", "receita_corrente_pc_real", "desp_saude_pc_real", "desp_saude_pct_receita",
    "dependencia_transferencias_pct", "divida_pct_rcl", "desp_previdencia_estadual_pct_receita",
]
SALTOS = ["receita_corrente_pc_real", "desp_saude_pc_real", "desp_previdencia_estadual_pc_real", "tx_internacao_60_mais"]


def _md(df: pd.DataFrame, casas: int = 2) -> str:
    if df.empty:
        return "_Nenhum caso._"
    fmt = df.copy()
    for c in fmt.columns:
        if pd.api.types.is_float_dtype(fmt[c]):
            fmt[c] = fmt[c].map(lambda v: "" if pd.isna(v) else f"{v:,.{casas}f}")
    cab = "| " + " | ".join(map(str, fmt.columns)) + " |\n|" + "---|" * fmt.shape[1]
    return cab + "\n" + "\n".join("| " + " | ".join(map(str, linha)) + " |" for linha in fmt.itertuples(index=False))


def cobertura_fontes() -> pd.DataFrame:
    """Para cada tabela intermediária: linhas, UFs, anos e duplicatas na chave."""
    linhas = []
    for arq in sorted(config.INTERMEDIARIO.glob("*.csv")):
        t = pd.read_csv(arq)
        chave = [c for c in ("cod_uf", "ano", "mes", "faixa_etaria") if c in t.columns]
        linhas.append({
            "tabela": arq.name, "linhas": len(t),
            "UFs": t["cod_uf"].nunique() if "cod_uf" in t else "Brasil",
            "anos": f"{t['ano'].min()}-{t['ano'].max()}",
            "chave": " + ".join(chave), "duplicatas_na_chave": int(t.duplicated(chave).sum()),
        })
    return pd.DataFrame(linhas)


def perdas_no_join() -> pd.DataFrame:
    """Quais UF-ano do recorte do painel NÃO existem em cada fonte (o que 'sumiria' em um inner join)."""
    grade = pd.MultiIndex.from_product([config.CODIGOS_UF, range(config.PAINEL_INICIO, config.PAINEL_FIM + 1)], names=CHAVE)
    linhas = []
    for nome in ("populacao_uf_ano.csv", "sih_uf_ano_faixa.csv", "pib_uf_ano.csv", "fiscal_uf_ano.csv"):
        t = pd.read_csv(config.INTERMEDIARIO / nome)
        presentes = pd.MultiIndex.from_frame(t[CHAVE].drop_duplicates())
        faltam = grade.difference(presentes)
        siglas = config.UFS.set_index("cod_uf")["sigla_uf"]
        linhas.append({"fonte": nome, "UF-ano esperados": len(grade), "presentes": len(grade) - len(faltam),
                       "faltantes": ", ".join(f"{siglas[c]}/{a}" for c, a in faltam) or "-"})
    return pd.DataFrame(linhas)


def ausentes(painel: pd.DataFrame) -> pd.DataFrame:
    n = painel.isna().sum()
    n = n[n > 0]
    linhas = []
    for col, qtd in n.items():
        onde = painel.loc[painel[col].isna(), ["sigla_uf", "ano"]]
        partes = []
        for ano, grupo in onde.groupby("ano"):
            partes.append(f"todas as UFs em {ano}" if len(grupo) == 27 else ", ".join(f"{u}/{ano}" for u in grupo["sigla_uf"]))
        resumo = "; ".join(partes)
        linhas.append({"variavel": col, "ausentes": int(qtd), "pct": 100 * qtd / len(painel), "onde": resumo})
    return pd.DataFrame(linhas)


def extremos(painel: pd.DataFrame, limite: float = 3.5) -> pd.DataFrame:
    """Escore z robusto (mediana e MAD) calculado DENTRO de cada ano, para comparar UFs entre si."""
    linhas = []
    for var in INDICADORES:
        validos = painel.dropna(subset=[var])  # anos sem dado (ex.: dívida em 2014) ficam de fora
        mediana = validos.groupby("ano")[var].transform("median").reindex(painel.index)
        mad = validos.groupby("ano")[var].transform(lambda s: (s - s.median()).abs().median()).reindex(painel.index)
        z = 0.6745 * (painel[var] - mediana) / mad.replace(0, np.nan)
        for i in painel.index[z.abs() > limite]:
            linhas.append({"variavel": var, "UF": painel.at[i, "sigla_uf"], "ano": painel.at[i, "ano"],
                           "valor": painel.at[i, var], "mediana_do_ano": mediana[i], "z_robusto": z[i]})
    if not linhas:
        return pd.DataFrame()
    t = pd.DataFrame(linhas)
    # resume: uma linha por variável e UF, com os anos em que aparece
    return (t.groupby(["variavel", "UF"])
             .agg(anos=("ano", lambda a: f"{a.min()}-{a.max()} ({len(a)} anos)" if len(a) > 1 else str(a.iloc[0])),
                  valor_medio=("valor", "mean"), mediana_das_UFs=("mediana_do_ano", "mean"),
                  z_robusto_max=("z_robusto", lambda s: s[s.abs().idxmax()]))
             .reset_index())


def saltos(painel: pd.DataFrame, limite: float = 40.0) -> pd.DataFrame:
    """Variações de um ano para o outro acima de `limite` % (em módulo): candidatos a erro de registro."""
    linhas = []
    p = painel.sort_values(CHAVE)
    for var in SALTOS:
        var_pct = 100 * (p[var] / p.groupby("cod_uf")[var].shift(1) - 1)
        for i in p.index[var_pct.abs() > limite]:
            linhas.append({"variavel": var, "UF": p.at[i, "sigla_uf"], "ano": p.at[i, "ano"],
                           "valor": p.at[i, var], "variacao_pct": var_pct[i]})
    return pd.DataFrame(linhas)


def consistencia(tabelas: dict[str, pd.DataFrame]) -> pd.DataFrame:
    painel, linhas = tabelas["painel_uf_ano"], []
    # 1) soma do PIB das UFs x PIB do Brasil (fontes diferentes: IBGE x Banco Central)
    br = pd.read_csv(config.INTERMEDIARIO / "pib_brasil_ano.csv").set_index("ano")["pib_brasil_nominal"]
    uf = pd.read_csv(config.INTERMEDIARIO / "pib_uf_ano.csv").groupby("ano")["pib_nominal"].sum()
    d = (100 * (uf / br - 1)).dropna()
    linhas.append({"checagem": "Soma do PIB das 27 UFs (IBGE) x PIB do Brasil (Banco Central)",
                   "resultado": f"diferença máxima de {d.abs().max():.3f}% ({d.index.min()}-{d.index.max()})"})
    # 2) soma da população das UFs x Brasil
    pu = tabelas["demografia_uf_ano"].groupby("ano")["pop_total"].sum()
    pb = tabelas["demografia_brasil_ano"].set_index("ano")["pop_total"]
    linhas.append({"checagem": "Soma da população das 27 UFs x total Brasil (mesma fonte)",
                   "resultado": f"diferença máxima de {(100 * (pu / pb - 1)).abs().max():.5f}%"})
    # 3) faixas plausíveis
    regras = {"pct_60_mais": (0, 40), "tx_internacao_60_mais": (20, 400), "desp_saude_pct_receita": (0, 40),
              "dependencia_transferencias_pct": (0, 100), "permanencia_media_60_mais": (2, 15)}
    for var, (lo, hi) in regras.items():
        fora = painel[(painel[var] < lo) | (painel[var] > hi)]
        linhas.append({"checagem": f"`{var}` dentro de [{lo}, {hi}]",
                       "resultado": "ok" if fora.empty else "FORA: " + ", ".join(f"{u}/{a}" for u, a in fora[["sigla_uf", "ano"]].values)})
    # 4) painel balanceado
    linhas.append({"checagem": "Painel balanceado (27 UFs em todos os anos, chave única)",
                   "resultado": "ok" if (painel.groupby("ano")["cod_uf"].nunique().eq(27).all()
                                         and not painel.duplicated(CHAVE).any()) else "FALHOU"})
    return pd.DataFrame(linhas)


def gerar_relatorio(tabelas: dict[str, pd.DataFrame]) -> None:
    painel = tabelas["painel_uf_ano"]
    manifesto = pd.read_csv(config.MANIFESTO)
    fontes = (manifesto.groupby("fonte").agg(arquivos=("arquivo", "count"), megabytes=("bytes", lambda b: b.sum() / 1e6),
                                              baixado_em=("data_acesso_utc", "max")).reset_index())
    partes = [
        "# Relatório de qualidade dos dados", "",
        "Gerado automaticamente por `src/envelhecimento/validacao.py` a cada execução do pipeline - não edite à mão.",
        "O relatório **aponta** problemas; ele não corrige nem remove nada.", "",
        "## 1. De onde vieram os arquivos brutos", "", _md(fontes), "",
        "Detalhe arquivo a arquivo (endereço, data e SHA-256): `data/raw/MANIFESTO.csv`.", "",
        "## 2. Tabelas limpas por fonte: tamanho, cobertura e chaves", "", _md(cobertura_fontes()), "",
        f"## 3. Cobertura no recorte do painel ({config.PAINEL_INICIO}-{config.PAINEL_FIM})", "",
        "UF-ano que faltam em cada fonte (o que desapareceria em um *inner join*):", "", _md(perdas_no_join()), "",
        "## 4. Valores ausentes no painel", "", _md(ausentes(painel)), "",
        "## 5. Checagens de consistência", "", _md(consistencia(tabelas)), "",
        "## 6. Valores extremos (comparação entre UFs dentro do mesmo ano)", "",
        "Critério: escore z robusto (mediana e MAD) acima de 3,5 em módulo. **Extremo não é sinônimo de erro**: "
        "o Distrito Federal, por exemplo, é extremo em quase tudo por ser uma UF-cidade. Investigar antes de decidir.", "",
        _md(extremos(painel)), "",
        "## 7. Saltos de um ano para o outro (acima de 40%)", "",
        "Candidatos a erro de registro ou mudança de classificação contábil. Conferir na fonte antes de usar.", "",
        _md(saltos(painel)), "",
    ]
    (config.DOCS / "relatorio_qualidade.md").write_text("\n".join(partes), encoding="utf-8", newline="\n")
    print("  -> docs/relatorio_qualidade.md")
