import numpy as np
import streamlit as st
from scipy import stats

from dashboard import graficos, mapas
from dashboard.dados import carregar_base, carregar_mapa_uf, carregar_modelo, filtrar, media_ponderada
from dashboard.filtros import INDICADORES, barra_lateral, escolher_chave

st.set_page_config(page_title="ENEM x PIB dos municípios", layout="wide")


def numero(x, casas=0):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "-"
    return f"{x:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


chave = escolher_chave()
base = carregar_base(chave)
f = barra_lateral(base)
df = filtrar(base, f)

st.title("ENEM x PIB dos municípios")
st.caption("Fontes: microdados do ENEM 2019, 2022 e 2023 (INEP) e PIB dos Municípios e população (IBGE).")

if df.empty:
    st.warning("Nenhum município com esses filtros.")
    st.stop()

duas_redes = df[(df["n_publica"] >= 10) & (df["n_privada"] >= 10)]
rho = stats.spearmanr(df["pib_per_capita"], df["nota_media"])[0] if len(df) > 5 else None

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Municípios", numero(df["cod_municipio"].nunique()))
c2.metric("Alunos válidos", numero(df["participantes_validos"].sum()))
c3.metric("Nota média", numero(media_ponderada(df, "nota_media"), 1))
c4.metric("Diferença privada - pública", numero(media_ponderada(duas_redes, "gap_priv_pub"), 1))
c5.metric("Correlação PIB pc x nota", numero(rho, 2))

abas = st.tabs(["Mapas", "Pergunta 1", "Pergunta 2", "Pergunta 3", "Modelo", "Dados"])

with abas[0]:
    col = f["indicador"]
    titulo = INDICADORES[col]
    m1, m2 = st.columns(2)
    m1.plotly_chart(mapas.mapa_uf(df, carregar_mapa_uf(), col, titulo), width="stretch")
    m2.plotly_chart(mapas.mapa_municipios(df, col, titulo), width="stretch")
    st.caption("No mapa por UF o valor é a média ponderada pelo número de alunos. "
               "No mapa de municípios, o tamanho do ponto é o número de alunos.")

with abas[1]:
    st.subheader("Municípios mais ricos têm nota maior no ENEM?")
    if len(df) > 5:
        fig, dobro = graficos.dispersao_pib_nota(df)
        st.write(f"Correlação de Spearman: **{numero(rho, 3)}**. Pela reta de tendência, dobrar o PIB per capita "
                 f"está associado a **{numero(dobro, 1)} pontos** na nota média.")
        st.plotly_chart(fig, width="stretch")
        st.plotly_chart(graficos.nota_por_quintil(df), width="stretch")
    else:
        st.info("Poucos municípios para calcular.")

with abas[2]:
    st.subheader("A diferença entre escola privada e pública muda com a riqueza do município?")
    if duas_redes["quintil_pib_pc"].nunique() < 2:
        st.info("Poucos municípios com pelo menos 10 alunos em cada rede nesse filtro.")
    else:
        g1, g2 = st.columns(2)
        g1.plotly_chart(graficos.caixa_diferenca_redes(duas_redes), width="stretch")
        g2.plotly_chart(graficos.nota_por_rede(duas_redes), width="stretch")
        grupos = [x["gap_priv_pub"] for _, x in duas_redes.groupby("quintil_pib_pc")]
        H, p = stats.kruskal(*grupos)
        st.write(f"Kruskal-Wallis entre os quintis: H = {numero(H, 1)}, p = {numero(p, 4)} "
                 f"({len(duas_redes)} municípios com 10 ou mais alunos em cada rede).")

with abas[3]:
    st.subheader("O tipo de economia do município importa além do PIB per capita?")
    setores = {"part_agro": "Agropecuária", "part_adm_publica": "Administração pública",
               "part_industria": "Indústria", "part_servicos": "Serviços"}
    setor = st.selectbox("Setor", list(setores), format_func=setores.get)
    d3 = df.dropna(subset=[setor])
    if d3.empty:
        st.info("Os dados de setores do IBGE só existem para 2019. Selecione 2019 no filtro de ano.")
    else:
        st.plotly_chart(graficos.setor_x_nota(d3, setor, setores[setor]), width="stretch")
        r = d3[[setor, "nota_media", "log_pib_pc"]].rank()
        res_x = r[setor] - np.polyval(np.polyfit(r["log_pib_pc"], r[setor], 1), r["log_pib_pc"])
        res_y = r["nota_media"] - np.polyval(np.polyfit(r["log_pib_pc"], r["nota_media"], 1), r["log_pib_pc"])
        rp, pp = stats.pearsonr(res_x, res_y)
        st.write(f"Correlação parcial (controlando pelo PIB per capita): **{numero(rp, 3)}**, p = {numero(pp, 4)}.")
        st.caption("Os dados de valor adicionado por setor do IBGE só estavam disponíveis para 2019.")

with abas[4]:
    st.subheader("Random Forest: quem vai melhor ou pior do que a economia sugere")
    residuos, metricas, importancias = carregar_modelo()
    if residuos is None:
        st.info("Rode o notebook para gerar os resultados do modelo.")
    else:
        st.write("O modelo prevê a nota média do município só com dados do IBGE. Pontos vermelhos tiveram nota "
                 "acima do previsto e azuis abaixo. O modelo usa só 2019, ano em que há dados de setores.")
        r = residuos.merge(df[["cod_municipio", "ano", "lat", "lon", "participantes_validos"]],
                           on=["cod_municipio", "ano"])
        m1, m2 = st.columns([1.4, 1])
        if r.empty:
            m1.info("Nenhum município do modelo nesse filtro (use 2019 e o município da escola).")
        else:
            m1.plotly_chart(mapas.mapa_residuos(r), width="stretch")
        m2.plotly_chart(graficos.importancia_variaveis(importancias), width="stretch")

        tabela = metricas.rename(columns={"variaveis": "Variáveis", "algoritmo": "Modelo",
                                          "R2_cv": "R² (validação)", "MAE_cv": "Erro médio (pontos)"})
        st.dataframe(tabela.round(3), hide_index=True)

        if not r.empty:
            colunas = ["municipio", "uf", "nota_media", "nota_prevista_ibge", "residuo_ibge"]
            t1, t2 = st.columns(2)
            t1.write("Mais acima do esperado")
            t1.dataframe(r.nlargest(10, "residuo_ibge")[colunas].round(1), hide_index=True)
            t2.write("Mais abaixo do esperado")
            t2.dataframe(r.nsmallest(10, "residuo_ibge")[colunas].round(1), hide_index=True)

with abas[5]:
    colunas = ["ano", "municipio", "uf", "regiao", "porte", "participantes_validos", "nota_media",
               "nota_mt", "nota_redacao", "taxa_abstencao", "nota_publica", "nota_privada",
               "gap_priv_pub", "pib_per_capita", "quintil_pib_pc"]
    st.dataframe(df[colunas].sort_values("nota_media", ascending=False), hide_index=True)
    st.download_button("Baixar CSV", df[colunas].to_csv(index=False).encode("utf-8"),
                       "enem_pib_filtrado.csv", "text/csv")
