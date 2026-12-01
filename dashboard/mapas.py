import plotly.express as px

from .dados import media_ponderada

ESCALA = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
DIVERGENTE = [[0, "#1757ac"], [0.5, "#efefef"], [1, "#dc3c3d"]]
CENTRO_BRASIL = {"lat": -14, "lon": -52}


def mapa_uf(df, geojson, coluna, titulo):
    t = (df.groupby(["cod_uf", "uf"])
           .apply(lambda g: media_ponderada(g, coluna), include_groups=False)
           .rename("valor").reset_index())
    t["cod_uf"] = t["cod_uf"].astype(int).astype(str)
    fig = px.choropleth(t, geojson=geojson, locations="cod_uf", featureidkey="properties.codarea",
                        color="valor", color_continuous_scale=ESCALA, hover_name="uf",
                        hover_data={"cod_uf": False, "valor": ":.2f"}, labels={"valor": titulo})
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(height=520, margin=dict(l=0, r=0, t=50, b=0), title=f"{titulo} por UF")
    return fig


def mapa_municipios(df, coluna, titulo):
    d = df.sort_values("ano").drop_duplicates("cod_municipio", keep="last")
    d = d.dropna(subset=["lat", coluna])
    zoom = 3.2 if d["uf"].nunique() > 5 else 5
    centro = {"lat": d["lat"].mean(), "lon": d["lon"].mean()} if len(d) else CENTRO_BRASIL
    fig = px.scatter_map(d, lat="lat", lon="lon", color=coluna, size="participantes_validos", size_max=18,
                         color_continuous_scale=ESCALA, hover_name="municipio",
                         hover_data={"uf": True, coluna: ":.2f", "lat": False, "lon": False},
                         labels={coluna: titulo}, zoom=zoom, center=centro, map_style="carto-positron")
    fig.update_layout(height=520, margin=dict(l=0, r=0, t=50, b=0), title=f"{titulo} por município")
    return fig


def mapa_residuos(r):
    limite = r["residuo_ibge"].abs().quantile(0.95)
    fig = px.scatter_map(r.dropna(subset=["lat"]), lat="lat", lon="lon", color="residuo_ibge",
                         color_continuous_scale=DIVERGENTE, range_color=(-limite, limite),
                         size="participantes_validos", size_max=15, hover_name="municipio",
                         hover_data={"uf": True, "nota_media": ":.1f", "nota_prevista_ibge": ":.1f",
                                     "residuo_ibge": ":+.1f", "lat": False, "lon": False},
                         labels={"residuo_ibge": "Real - previsto", "nota_media": "Nota real",
                                 "nota_prevista_ibge": "Nota prevista"},
                         zoom=3.2, center=CENTRO_BRASIL, map_style="carto-positron")
    fig.update_layout(height=520, margin=dict(l=0, r=0, t=50, b=0),
                      title="Nota real - nota prevista pelo modelo (só dados do IBGE)")
    return fig
