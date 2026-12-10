# Bibliotecas
import streamlit as st
import pandas as pd
from pathlib import Path

# Arquivos
PASTA = Path(__file__).resolve().parents[1]
ARQ_FILMES = PASTA / "Dados" / "filme.csv"
ARQ_SESSOES = PASTA / "Dados" / "sessao.csv"
ARQ_LOGO = PASTA / "Assets" / "CineX.png"

st.set_page_config(page_title="Filmes em Cartaz", page_icon="🎬", layout="wide")

# Cabeçalho
if ARQ_LOGO.exists():
    st.image(str(ARQ_LOGO), width=950)

st.title("🎬 Filmes em Cartaz")
st.caption("Confira os filmes disponíveis, suas informações e valores dos ingressos.")
st.divider()

# Carregar dados
try:
    filmes = pd.read_csv(ARQ_FILMES, encoding="utf-8-sig", dtype=str).fillna("")
    sessoes = pd.read_csv(ARQ_SESSOES, encoding="utf-8-sig", dtype=str).fillna("")
except FileNotFoundError as erro:
    st.error(f"Arquivo não encontrado: {erro.filename}")
    st.stop()
except (pd.errors.ParserError, pd.errors.EmptyDataError) as erro:
    st.error(f"Não foi possível ler os arquivos: {erro}")
    st.stop()

if not {"ID", "Nome", "Gênero", "Classificação", "Duração", "Sinopse", "Valor"}.issubset(filmes.columns):
    st.error("Verifique as colunas do arquivo filme.csv.")
    st.stop()
if not {"filme", "sala", "sessao", "sessao2", "dia"}.issubset(sessoes.columns):
    st.error("Verifique as colunas do arquivo sessao.csv.")
    st.stop()

# Organizar filmes com sessões
filmes["Nome"] = filmes["Nome"].str.strip()
sessoes["filme"] = sessoes["filme"].str.strip()
filmes["Valor"] = pd.to_numeric(filmes["Valor"].str.replace(",", ".", regex=False), errors="coerce")
filmes = filmes[filmes["Nome"].isin(sessoes["filme"])]

if filmes.empty:
    st.warning("Não existem filmes em cartaz com sessões cadastradas.")
    st.stop()

col1, col2 = st.columns(2)
col1.metric("Filmes em cartaz", len(filmes))
col2.metric("Salas disponíveis", sessoes["sala"].nunique())
st.divider()

# Exibir filmes
colunas = st.columns(2, gap="large")
for i, (_, filme) in enumerate(filmes.iterrows()):
    with colunas[i % 2]:
        with st.container(border=True):
            st.subheader(f"🎥 {filme['Nome']}")
            st.write(f"**ID:** {filme['ID']}")
            st.write(f"**Gênero:** {filme['Gênero']}")
            st.write(f"**Classificação:** {filme['Classificação']}")
            st.write(f"**Duração:** {filme['Duração']}")
            st.write(f"**Sinopse:** {filme['Sinopse']}")
            valor = f"R$ {filme['Valor']:.2f}".replace(".", ",") if pd.notna(filme["Valor"]) else "Não informado"
            st.markdown(f"### 💰 Valor do ingresso: {valor}")

            disponiveis = sessoes[sessoes["filme"] == filme["Nome"]]
            with st.expander("📅 Consultar sessões disponíveis"):
                for _, sessao in disponiveis.iterrows():
                    horarios = [sessao[c] for c in ["sessao", "sessao2"] if sessao[c].strip()]
                    st.write(f"**Sala {sessao['sala']}** | **{sessao['dia']}**")
                    st.write("Horários: " + " e ".join(horarios))

st.divider()
st.caption("Sistema de Cinema DS | Dados consultados diretamente dos arquivos do sistema.")
