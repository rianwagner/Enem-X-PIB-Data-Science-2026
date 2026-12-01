import json
from pathlib import Path

import pandas as pd
import streamlit as st

PASTA = Path(__file__).resolve().parents[1] / "data"


@st.cache_data
def carregar_base(chave):
    df = pd.read_parquet(PASTA / "processed" / f"base_{chave}.parquet")
    df["porte"] = df["porte"].astype(str)
    return df


@st.cache_data
def carregar_modelo():
    pasta = PASTA / "processed"
    if not (pasta / "ml_residuos.parquet").exists():
        return None, None, None
    residuos = pd.read_parquet(pasta / "ml_residuos.parquet")
    metricas = pd.read_parquet(pasta / "ml_metricas.parquet")
    importancias = pd.read_parquet(pasta / "ml_importancias.parquet")
    return residuos, metricas, importancias


@st.cache_data
def carregar_mapa_uf():
    with open(PASTA / "geo" / "uf.geojson", encoding="utf-8") as f:
        return json.load(f)


def filtrar(df, f):
    out = df[df["ano"].isin(f["anos"])
             & df["regiao"].isin(f["regioes"])
             & df["porte"].isin(f["portes"])
             & df["quintil_pib_pc"].between(f["quintis"][0], f["quintis"][1])
             & (df["participantes_validos"] >= f["minimo_alunos"])]
    if f["ufs"]:
        out = out[out["uf"].isin(f["ufs"])]
    return out[out["pib_per_capita"].notna()]


def media_ponderada(df, coluna, peso="participantes_validos"):
    d = df[[coluna, peso]].dropna()
    if d.empty or d[peso].sum() == 0:
        return None
    return (d[coluna] * d[peso]).sum() / d[peso].sum()
