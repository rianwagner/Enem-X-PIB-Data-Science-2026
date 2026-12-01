import streamlit as st

REGIOES = ["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]
PORTES = ["Até 20 mil", "20–100 mil", "100–500 mil", "Mais de 500 mil"]

INDICADORES = {
    "nota_media": "Nota média",
    "nota_mt": "Nota de matemática",
    "nota_redacao": "Nota de redação",
    "taxa_abstencao": "Taxa de abstenção",
    "gap_priv_pub": "Diferença privada - pública",
    "pct_privada": "% de alunos de escola privada",
    "pct_renda_ate_1sm": "% com renda familiar até 1 salário mínimo",
    "pib_per_capita": "PIB per capita (R$)",
}


def escolher_chave():
    opcoes = {"escola": "Município da escola", "prova": "Município da prova"}
    return st.sidebar.radio("Município de referência", list(opcoes), format_func=opcoes.get)


def barra_lateral(base):
    st.sidebar.header("Filtros")
    anos = sorted(base["ano"].unique())

    f = {}
    f["anos"] = st.sidebar.multiselect("Ano", anos, default=anos)
    f["regioes"] = st.sidebar.multiselect("Região", REGIOES, default=REGIOES)

    ufs = sorted(base.loc[base["regiao"].isin(f["regioes"]), "uf"].dropna().unique())
    f["ufs"] = st.sidebar.multiselect("UF", ufs, placeholder="Todas")

    f["portes"] = st.sidebar.multiselect("Porte do município", PORTES, default=PORTES)
    f["quintis"] = st.sidebar.slider("Quintil de PIB per capita (1 = mais pobres)", 1, 5, (1, 5))
    f["minimo_alunos"] = st.sidebar.slider("Mínimo de alunos válidos no município", 1, 200, 30)
    f["indicador"] = st.sidebar.selectbox("Indicador dos mapas", list(INDICADORES),
                                          format_func=INDICADORES.get)
    return f
