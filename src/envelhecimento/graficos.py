"""Estilo único para todos os gráficos do projeto (notebooks e slides).

Uso em um notebook:
    from envelhecimento import graficos as g
    g.aplicar_estilo()
    ax.plot(..., color=g.CORES_REGIAO["Nordeste"])
    g.salvar(fig, "01_envelhecimento_brasil")   # grava em figures/

Regras adotadas: um eixo y por gráfico (nunca dois), cor fixa por região em todos os gráficos,
uma única cor em escala clara->escura para magnitudes (mapas), grade discreta, e título dizendo
o que o gráfico mostra com a unidade no eixo.
"""
from __future__ import annotations

import geopandas as gpd
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from . import config

TEXTO = "#191919"
TEXTO_SECUNDARIO = "#666666"
GRADE = "#e7e7e7"
EIXO = "#c2c2c2"

AZUL, LARANJA, AGUA, AMARELO, MAGENTA = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"
CINZA = "#9c9c9c"

# A cor segue a região, sempre a mesma, em qualquer gráfico.
CORES_REGIAO = {"Norte": AGUA, "Nordeste": LARANJA, "Sudeste": AZUL, "Sul": MAGENTA, "Centro-Oeste": AMARELO}
ORDEM_REGIOES = list(CORES_REGIAO)

# Escala sequencial (uma só cor, do claro ao escuro) para magnitudes: mapas e mapas de calor.
SEQUENCIAL = LinearSegmentedColormap.from_list("azul", ["#cce3fd", "#84b9f3", "#338ced", "#1757ac", "#0e3d7e"])
# Escala divergente (duas cores e cinza neutro no meio) para valores com sinal: correlações, desvios.
DIVERGENTE = LinearSegmentedColormap.from_list("div", ["#c2531d", "#f47230", "#efefef", "#257de0", "#0f4a96"])


def aplicar_estilo() -> None:
    mpl.rcParams.update({
        "figure.figsize": (9, 5), "figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight",
        "figure.facecolor": "white", "axes.facecolor": "white",
        "font.size": 11, "text.color": TEXTO,
        "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 12,
        "axes.labelcolor": TEXTO_SECUNDARIO, "axes.labelsize": 10.5,
        "axes.edgecolor": EIXO, "axes.linewidth": 0.8,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRADE, "grid.linewidth": 0.8,
        "axes.axisbelow": True,
        "xtick.color": TEXTO_SECUNDARIO, "ytick.color": TEXTO_SECUNDARIO,
        "xtick.labelsize": 10, "ytick.labelsize": 10, "ytick.left": False,
        "lines.linewidth": 2, "lines.markersize": 7,
        "legend.frameon": False, "legend.fontsize": 10,
        "axes.prop_cycle": mpl.cycler(color=[AZUL, LARANJA, AGUA, AMARELO, MAGENTA]),
        "axes.formatter.use_locale": False,
    })


def milhar(ax, eixo: str = "y", casas: int = 0) -> None:
    """Formata o eixo no padrão brasileiro (1.234,5)."""
    def fmt(v, _):
        return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    (ax.yaxis if eixo == "y" else ax.xaxis).set_major_formatter(mpl.ticker.FuncFormatter(fmt))


def legenda_regioes(ax, **kwargs) -> None:
    marcas = [plt.Line2D([], [], marker="o", linestyle="", color=c, label=r) for r, c in CORES_REGIAO.items()]
    ax.legend(handles=marcas, **{"loc": "best", "title": None, **kwargs})


def malha_ufs() -> gpd.GeoDataFrame:
    """Polígonos das 27 UFs, já com sigla e região, prontos para `malha.merge(dados, on='cod_uf')`."""
    malha = gpd.read_file(config.BRUTO / "ibge_malha" / "ufs.geojson")
    malha["cod_uf"] = malha["codarea"].astype(int)
    return malha[["cod_uf", "geometry"]].merge(config.UFS, on="cod_uf")


# deslocamento (em graus) do rótulo das UFs pequenas demais para caber o número dentro
_ROTULO_FORA = {"RN": (3.0, 1.6), "PB": (3.6, 0.6), "PE": (5.6, -0.6), "AL": (3.2, -1.2), "SE": (3.2, -2.2),
                "ES": (2.8, -0.4), "RJ": (3.0, -1.8), "DF": (9.5, 1.2)}


def mapa(dados, coluna: str, titulo: str, rotulo: str, ax=None, casas: int = 1, vmin=None, vmax=None):
    """Mapa coroplético por UF com o valor escrito em cada estado."""
    geo = malha_ufs().merge(dados[["cod_uf", coluna]], on="cod_uf")
    if ax is None:
        _, ax = plt.subplots(figsize=(7.5, 7.5))
    geo.plot(column=coluna, cmap=SEQUENCIAL, edgecolor="white", linewidth=0.8, ax=ax, legend=True, vmin=vmin, vmax=vmax,
             legend_kwds={"label": rotulo, "shrink": 0.55, "orientation": "horizontal", "pad": 0.02})
    lo, hi = (geo[coluna].min() if vmin is None else vmin), (geo[coluna].max() if vmax is None else vmax)
    for _, linha in geo.iterrows():
        ponto = linha.geometry.representative_point()
        texto = f"{linha[coluna]:.{casas}f}".replace(".", ",")
        if linha["sigla_uf"] in _ROTULO_FORA:  # estados pequenos: rótulo fora do mapa, ligado por um traço
            dx, dy = _ROTULO_FORA[linha["sigla_uf"]]
            ax.annotate(f"{linha['sigla_uf']} {texto}", (ponto.x, ponto.y), xytext=(ponto.x + dx, ponto.y + dy),
                        ha="left", va="center", fontsize=7.5, color=TEXTO,
                        arrowprops={"arrowstyle": "-", "color": EIXO, "linewidth": 0.7, "shrinkA": 1, "shrinkB": 0})
        else:
            escuro = (linha[coluna] - lo) / (hi - lo) > 0.55
            ax.annotate(texto, (ponto.x, ponto.y), ha="center", va="center", fontsize=7.5,
                        color="white" if escuro else TEXTO)
    ax.set_title(titulo)
    ax.set_axis_off()
    return ax


def salvar(fig, nome: str) -> None:
    config.FIGURAS.mkdir(exist_ok=True)
    fig.savefig(config.FIGURAS / f"{nome}.png")
