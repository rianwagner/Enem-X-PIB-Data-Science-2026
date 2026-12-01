import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from .dados import media_ponderada
from .filtros import REGIOES

CORES_REGIAO = {"Norte": "#257de0", "Nordeste": "#f47230", "Centro-Oeste": "#00b894",
                "Sudeste": "#f2a600", "Sul": "#ee7fac"}
CORES_REDE = {"Pública": "#257de0", "Privada": "#f47230"}
LAYOUT = dict(template="plotly_white", margin=dict(l=10, r=10, t=50, b=10), legend_title_text="")


def dispersao_pib_nota(df):
    fig = px.scatter(df, x="pib_per_capita", y="nota_media", color="regiao", log_x=True,
                     size="participantes_validos", size_max=20, opacity=0.6,
                     color_discrete_map=CORES_REGIAO, category_orders={"regiao": REGIOES},
                     hover_name="municipio", hover_data={"uf": True, "ano": True},
                     labels={"pib_per_capita": "PIB per capita (R$, escala log)",
                             "nota_media": "Nota média", "regiao": "Região"})
    x = np.log10(df["pib_per_capita"])
    a, b = np.polyfit(x, df["nota_media"], 1)
    xs = np.linspace(x.min(), x.max(), 50)
    fig.add_trace(go.Scatter(x=10 ** xs, y=a * xs + b, mode="lines", name="Tendência",
                             line=dict(color="black", dash="dash", width=2)))
    fig.update_layout(LAYOUT, height=520, title="Nota média x PIB per capita")
    return fig, a * np.log10(2)


def nota_por_quintil(df):
    t = (df.groupby(["quintil_pib_pc", "regiao"])
           .apply(lambda g: media_ponderada(g, "nota_media"), include_groups=False)
           .rename("nota").reset_index())
    fig = px.line(t, x="quintil_pib_pc", y="nota", color="regiao", markers=True,
                  color_discrete_map=CORES_REGIAO, category_orders={"regiao": REGIOES},
                  labels={"quintil_pib_pc": "Quintil de PIB per capita", "nota": "Nota média"})
    fig.update_traces(line_width=2, marker_size=9)
    fig.update_layout(LAYOUT, height=380, title="Nota média por quintil de PIB per capita")
    fig.update_xaxes(dtick=1)
    return fig


def caixa_diferenca_redes(g):
    fig = px.box(g, x="quintil_pib_pc", y="gap_priv_pub", points=False,
                 labels={"quintil_pib_pc": "Quintil de PIB per capita",
                         "gap_priv_pub": "Nota privada - nota pública"})
    fig.update_traces(marker_color="#257de0")
    fig.add_hline(y=0, line_color="gray")
    fig.update_layout(LAYOUT, height=420, title="Diferença privada - pública por município")
    return fig


def nota_por_rede(g):
    linhas = []
    for q, x in g.groupby("quintil_pib_pc"):
        linhas.append({"quintil": q, "Rede": "Pública", "nota": np.average(x["nota_publica"], weights=x["n_publica"])})
        linhas.append({"quintil": q, "Rede": "Privada", "nota": np.average(x["nota_privada"], weights=x["n_privada"])})
    fig = px.line(pd.DataFrame(linhas), x="quintil", y="nota", color="Rede", markers=True,
                  color_discrete_map=CORES_REDE,
                  labels={"quintil": "Quintil de PIB per capita", "nota": "Nota média"})
    fig.update_traces(line_width=2, marker_size=9)
    fig.update_layout(LAYOUT, height=420, title="Nota média por rede")
    fig.update_xaxes(dtick=1)
    return fig


def setor_x_nota(df, setor, nome_setor):
    fig = px.scatter(df, x=setor, y="nota_media", color="regiao", facet_col="quintil_pib_pc",
                     color_discrete_map=CORES_REGIAO, opacity=0.55, hover_name="municipio",
                     category_orders={"regiao": REGIOES, "quintil_pib_pc": [1, 2, 3, 4, 5]},
                     labels={setor: nome_setor, "nota_media": "Nota média",
                             "quintil_pib_pc": "Quintil", "regiao": "Região"})
    fig.update_xaxes(tickformat=".0%")
    fig.update_layout(LAYOUT, height=440, title=f"{nome_setor} na economia x nota média, por quintil de PIB per capita")
    return fig


def importancia_variaveis(imp):
    nomes = {"pct_renda_ate_1sm": "% renda até 1 SM", "pct_ppi": "% pretos, pardos e indígenas",
             "pct_privada": "% escola privada", "part_servicos": "Peso dos serviços",
             "log_pop": "População (log)", "log_pib_pc": "PIB per capita (log)",
             "part_agro": "Peso da agropecuária", "pct_feminino": "% mulheres",
             "part_adm_publica": "Peso da adm. pública", "part_industria": "Peso da indústria",
             "reg_Sudeste": "Região Sudeste", "reg_Sul": "Região Sul", "reg_Norte": "Região Norte",
             "reg_Nordeste": "Região Nordeste", "reg_Centro-Oeste": "Região Centro-Oeste"}
    d = imp.head(10).copy()
    d["nome"] = d["variavel"].map(nomes).fillna(d["variavel"])
    d = d.sort_values("importancia")
    fig = px.bar(d, x="importancia", y="nome", orientation="h", error_x="dp",
                 labels={"importancia": "Queda no R² ao embaralhar a variável", "nome": ""})
    fig.update_traces(marker_color="#257de0")
    fig.update_layout(LAYOUT, height=480, title="Importância das variáveis (Random Forest)")
    return fig
