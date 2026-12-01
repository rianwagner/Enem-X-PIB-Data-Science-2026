# ENEM x PIB dos municípios

Trabalho prático final de Ferramentas para Data Science.

Grupo: Rian Wagner Costa, João Pedro Vecchietti e Rodrigo Zonzin


## O que é

Cruzamos os microdados do ENEM 2019, 2022 e 2023 (INEP) com o PIB dos Municípios e a população (IBGE), usando o código IBGE do município e o ano.

Perguntas:
1. Municípios mais ricos (PIB per capita maior) têm nota média maior no ENEM?
2. A diferença de nota entre escola privada e pública muda com a riqueza do município?
3. O tipo de economia do município (agropecuária, indústria, administração pública) influencia a nota além do PIB per capita?

## Arquivos

```
notebooks/trabalho_final.ipynb   coleta, limpeza, análise, testes, perguntas e Random Forest
app.py                           dashboard (streamlit)
dashboard/dados.py               leitura dos dados e filtros
dashboard/filtros.py             barra lateral
dashboard/graficos.py            gráficos das perguntas e do modelo
dashboard/mapas.py               mapas por UF e por município
data/processed/                  dados gerados pelo notebook (usados pelo dashboard)
data/geo/                        mapas do IBGE (geojson)
docs/dicionario_dados.md         dicionário de dados
requirements.txt
```

## Como rodar

```bash
pip install -r requirements.txt
streamlit run app.py
```

O notebook foi rodado no Google Colab, com os zips dos microdados do ENEM no Google Drive (os arquivos são grandes demais para o GitHub). Ele baixa o PIB e a população pela API do SIDRA (IBGE) e salva os resultados em `data/processed/`.

## Fontes

- INEP, microdados do ENEM: https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/enem
- IBGE, PIB dos Municípios (SIDRA, tabela 5938), estimativas de população (tabela 6579), Censo 2022 (tabela 4709) e malhas territoriais: https://sidra.ibge.gov.br
