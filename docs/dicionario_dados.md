# Dicionário de dados

## Fonte 1 — INEP: Microdados do ENEM (2019, 2022, 2023)
- **Origem:** https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/enem (arquivo `microdados_enem_<ano>.zip`, pasta `DADOS/`)
- **Estrutura:** CSV separado por `;`, codificação latin-1, uma linha por inscrito (~3,4 a 5 milhões por ano, ~76 colunas). O dicionário oficial está no próprio zip (`DICIONÁRIO/`).
- **Colunas usadas:**

| Coluna | Descrição | Uso |
|---|---|---|
| `NU_ANO` | ano do exame | chave temporal |
| `CO_MUNICIPIO_PROVA` | código IBGE (7 dígitos) do município de aplicação | chave geográfica (base_prova) |
| `CO_MUNICIPIO_ESC` | código IBGE do município da escola (concluintes que informaram a escola) | chave geográfica (base_escola) |
| `TP_ST_CONCLUSAO` | situação do ensino médio (2 = concluindo no ano) | filtra concluintes |
| `IN_TREINEIRO` | 1 = treineiro | excluídos |
| `TP_DEPENDENCIA_ADM_ESC` | 1 federal, 2 estadual, 3 municipal, 4 privada | tipo de escola |
| `TP_ESCOLA` | 1 não respondeu, 2 pública, 3 privada | tipo de escola (reserva) |
| `TP_SEXO`, `TP_COR_RACA` | sexo; cor/raça (0 a 5) | perfil |
| `Q006` | renda familiar mensal (A = nenhuma … Q = mais de 20 SM) | % até 1 SM (A ou B) |
| `TP_PRESENCA_CN/CH/LC/MT` | 0 faltou, 1 presente, 2 eliminado | participante válido |
| `NU_NOTA_CN/CH/LC/MT/REDACAO` | notas das 4 provas e da redação | desempenho |

## Fonte 2 — IBGE
| Conjunto | Origem (API) | Estrutura |
|---|---|---|
| PIB dos Municípios | SIDRA tabela 5938, `apisidra.ibge.gov.br/values/t/5938/n6/all/v/37,498,513,517,6575,525/p/<ano>` | 1 linha por município × variável × ano; valores em R$ mil |
| Estimativas de população | SIDRA tabela 6579, variável 9324 | município × ano |
| Censo 2022 | SIDRA tabela 4709, variável 93 | população residente em 2022 |
| Localidades | `servicodados.ibge.gov.br/api/v1/localidades/municipios` | código e nome |
| Malhas | `servicodados.ibge.gov.br/api/v3/malhas/paises/BR?intrarregiao=UF|municipio` | GeoJSON (`properties.codarea`) |

Variáveis da 5938: 37 = PIB a preços correntes; 498 = VA bruto total; 513 = VA agropecuária; 517 = VA indústria; 6575 = VA serviços (exceto adm. pública); 525 = VA administração, defesa, educação e saúde públicas e seguridade social.

## Bases integradas (`data/processed/`)
`base_escola.parquet` e `base_prova.parquet` têm uma linha por **município × ano do ENEM**.

| Coluna | Descrição | Fonte |
|---|---|---|
| `cod_municipio`, `ano` | código IBGE (7 dígitos) e ano do ENEM | chave |
| `inscritos` | inscritos não treineiros | INEP |
| `participantes_validos` | presentes nas 4 provas e com nota de redação | INEP |
| `taxa_abstencao` | 1 − válidos / inscritos | INEP |
| `nota_cn`, `nota_ch`, `nota_lc`, `nota_mt`, `nota_redacao` | médias por prova (válidos) | INEP |
| `nota_media`, `nota_dp` | média e desvio-padrão da média das 5 notas | INEP |
| `n_publica`, `n_privada`, `nota_publica`, `nota_privada` | válidos e nota média por rede | INEP |
| `gap_priv_pub` | nota privada − nota pública | INEP |
| `pct_privada`, `pct_renda_ate_1sm`, `pct_ppi`, `pct_feminino` | composição dos participantes | INEP |
| `ano_pib`, `ano_pop` | ano de referência do PIB e da população usados | IBGE |
| `pib`, `va_*` | PIB e valor adicionado por setor (R$ mil) | IBGE |
| `populacao`, `pib_per_capita`, `log_pib_pc` | população; PIB per capita (R$); log10 | IBGE |
| `part_agro`, `part_industria`, `part_servicos`, `part_adm_publica` | participação do setor no VA total | IBGE |
| `quintil_pib_pc` | quintil do PIB per capita no ano (1 = mais pobres) | derivado |
| `porte` | faixa de população | derivado |
| `municipio`, `uf`, `cod_uf`, `regiao`, `lat`, `lon` | identificação e centroide | IBGE |
| `amostra_suficiente` | `participantes_validos ≥ 30` | derivado |

`enem_escola_<ano>.parquet` e `enem_prova_<ano>.parquet`: médias do ENEM por município antes da junção com o IBGE.

`enem_amostra_<ano>.parquet`: amostra aleatória de 2% dos alunos válidos (notas, rede, sexo, cor/raça, Q006).

`municipios.parquet`: código, nome e centro aproximado (lat/lon) de cada município.
`ml_*.parquet`: métricas, importâncias e resíduos do modelo Random Forest.
