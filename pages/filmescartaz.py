#Bibliotecas
import streamlit as st
import csv

#titulo
<<<<<<< HEAD
coluna = st.columns(1)
with coluna[0]:
    with st.container(border = True):
        st.image("Assets/CineX.png", width = 950)
st.title("Filmes em cartaz:")
with open("Dados/filme.csv", "r", encoding="utf-8-sig") as Filme:
    Leitura = csv.reader(Filme, delimiter = ",")
    next(Leitura)

    for linha in Leitura:
        st.subheader(f"Filme: **{linha[1]}**")
        st.text(f"Sinopse: {linha[5]}")
        st.text(f"ID: {linha[0]}")
=======


import streamlit as st
import pandas as pd
from pathlib import Path

# =========================================================
# CONFIGURAÇÃO
# =========================================================

st.set_page_config(
    page_title="Filmes em Cartaz",
    page_icon="🎬",
    layout="wide"
)

PASTA_PROJETO = Path(__file__).resolve().parents[1]

ARQ_FILMES = PASTA_PROJETO / "Dados" / "filme.csv"
ARQ_SESSOES = PASTA_PROJETO / "Dados" / "sessao.csv"
ARQ_LOGO = PASTA_PROJETO / "Assets" / "CineX.png"

# =========================================================
# CABEÇALHO
# =========================================================

if ARQ_LOGO.exists():
    coluna = st.columns([1, 3, 1])

    with coluna[1]:
        st.image(str(ARQ_LOGO), use_container_width=True)

st.title("🎬 Filmes em Cartaz")
st.caption("Confira os filmes disponíveis, suas informações e valores dos ingressos.")
st.divider()

# =========================================================
# CARREGAR ARQUIVOS
# =========================================================

if not ARQ_FILMES.exists():
    st.error("O arquivo Dados/filme.csv não foi encontrado.")
    st.stop()

if not ARQ_SESSOES.exists():
    st.error("O arquivo Dados/sessao.csv não foi encontrado.")
    st.stop()

try:
    filmes_df = pd.read_csv(
        ARQ_FILMES,
        encoding="utf-8-sig",
        dtype=str
    ).fillna("")

    sessoes_df = pd.read_csv(
        ARQ_SESSOES,
        encoding="utf-8-sig",
        dtype=str
    ).fillna("")

except Exception as erro:
    st.error(f"Erro ao carregar os arquivos: {erro}")
    st.stop()

# =========================================================
# VERIFICAR COLUNAS
# =========================================================

colunas_filmes = [
    "ID",
    "Nome",
    "Gênero",
    "Classificação",
    "Duração",
    "Sinopse",
    "Valor"
]

colunas_sessoes = [
    "filme",
    "sala",
    "sessao",
    "sessao2",
    "dia"
]

if not all(coluna in filmes_df.columns for coluna in colunas_filmes):
    st.error("Verifique as colunas do arquivo filme.csv.")
    st.stop()

if not all(coluna in sessoes_df.columns for coluna in colunas_sessoes):
    st.error("Verifique as colunas do arquivo sessao.csv.")
    st.stop()

# =========================================================
# ORGANIZAR OS DADOS
# =========================================================

filmes_df["Nome"] = filmes_df["Nome"].str.strip()
sessoes_df["filme"] = sessoes_df["filme"].str.strip()

filmes_df["Valor"] = pd.to_numeric(
    filmes_df["Valor"].str.replace(",", ".", regex=False),
    errors="coerce"
)

# Identificar filmes que possuem sessões cadastradas
filmes_com_sessao = sessoes_df["filme"].drop_duplicates().tolist()

filmes_cartaz = filmes_df[
    filmes_df["Nome"].isin(filmes_com_sessao)
].copy()

if filmes_cartaz.empty:
    st.warning("Não existem filmes em cartaz com sessões cadastradas.")
    st.stop()

# =========================================================
# RESUMO
# =========================================================

st.subheader("Confira os filmes disponíveis")

col1, col2 = st.columns(2)

with col1:
    st.metric("Filmes em cartaz", len(filmes_cartaz))

with col2:
    st.metric(
        "Salas disponíveis",
        sessoes_df["sala"].nunique()
    )

st.divider()

# =========================================================
# EXIBIR FILMES EM CARDS
# =========================================================

colunas = st.columns(2, gap="large")

for indice, (_, filme) in enumerate(filmes_cartaz.iterrows()):

    with colunas[indice % 2]:

        with st.container(border=True):

            st.subheader(f"🎥 {filme['Nome']}")

            st.write(f"**ID:** {filme['ID']}")
            st.write(f"**Gênero:** {filme['Gênero']}")
            st.write(f"**Classificação:** {filme['Classificação']}")
            st.write(f"**Duração:** {filme['Duração']}")

            st.write("**Sinopse:**")
            st.write(filme["Sinopse"])

            st.divider()

            if pd.notna(filme["Valor"]):
                st.markdown(
                    f"### 💰 Valor do ingresso: "
                    f"R$ {filme['Valor']:.2f}".replace(".", ",")
                )
            else:
                st.warning("Valor do ingresso não informado.")

            # Mostrar sessões disponíveis para o filme
            sessoes_filme = sessoes_df[
                sessoes_df["filme"] == filme["Nome"]
            ]

            with st.expander("📅 Consultar sessões disponíveis"):

                if sessoes_filme.empty:
                    st.info("Nenhuma sessão cadastrada.")
                else:
                    for _, sessao in sessoes_filme.iterrows():

                        st.write(
                            f"**Sala {sessao['sala']}** | "
                            f"**{sessao['dia']}**"
                        )

                        horarios = []

                        for coluna in ["sessao", "sessao2"]:
                            horario = str(sessao[coluna]).strip()

                            if horario:
                                horarios.append(horario)

                        st.write(
                            "Horários: " + " e ".join(horarios)
                        )

                        st.divider()

# =========================================================
# RODAPÉ
# =========================================================

st.divider()

st.caption(
    "Sistema de Cinema DS | Os filmes e valores são consultados "
    "diretamente do arquivo Dados/filme.csv."
)
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
