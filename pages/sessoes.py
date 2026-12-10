
# Bibliotecas
import streamlit as st
import pandas as pd
from pathlib import Path

# Caminhos dos arquivos
PASTA_DADOS = Path(__file__).resolve().parents[1] / "Dados"
ARQ_SESSOES = PASTA_DADOS / "sessao.csv"
ARQ_RESERVAS = PASTA_DADOS / "relatorio_assentos.csv"

# Título
st.title("Gerenciamento de Sessões")
st.caption("Consulte as salas, horários e assentos disponíveis.")
st.divider()

# Carregar informações
try:
    sessoes = pd.read_csv(ARQ_SESSOES, dtype=str).fillna("")
    reservas = pd.read_csv(ARQ_RESERVAS, dtype=str).fillna("")

    sessoes.columns = sessoes.columns.str.strip()
    reservas.columns = reservas.columns.str.strip()

    col_sessoes = ["filme", "sala", "sessao", "sessao2", "dia"]
    col_reservas = ["filme", "sala", "dia", "horario", "assento"]

    if not all(c in sessoes.columns for c in col_sessoes):
        st.error("Colunas inválidas no arquivo de sessões.")
        st.stop()

    if not all(c in reservas.columns for c in col_reservas):
        st.error("Colunas inválidas no relatório de assentos.")
        st.stop()

    for coluna in col_sessoes:
        sessoes[coluna] = sessoes[coluna].str.strip()

    for coluna in col_reservas:
        reservas[coluna] = reservas[coluna].str.strip()

except FileNotFoundError:
    st.error("Arquivo não encontrado na pasta Dados.")
    st.stop()

except Exception as erro:
    st.error(f"Erro ao carregar dados: {erro}")
    st.stop()

# Escolher sala
salas = sorted(sessoes["sala"].unique())

if not salas:
    st.warning("Nenhuma sala cadastrada.")
    st.stop()

sala = st.selectbox("Escolha a sala:", salas)
dados_sala = sessoes[sessoes["sala"] == sala]

# Escolher filme
filmes = sorted(dados_sala["filme"].unique())

if not filmes:
    st.warning("Nenhum filme encontrado.")
    st.stop()

filme = st.selectbox("Filme:", filmes)
dados_filme = dados_sala[dados_sala["filme"] == filme]

# Escolher dia
dias = sorted(dados_filme["dia"].unique())

if not dias:
    st.warning("Nenhum dia disponível.")
    st.stop()

dia = st.selectbox("Dia:", dias)
dados_dia = dados_filme[dados_filme["dia"] == dia]

# Escolher horário
horarios = sorted({
    horario
    for _, linha in dados_dia.iterrows()
    for horario in [linha["sessao"], linha["sessao2"]]
    if horario
})

if not horarios:
    st.warning("Nenhum horário disponível.")
    st.stop()

horario = st.selectbox("Horário:", horarios)

st.divider()

# Informações da sessão
st.subheader("Informações da sessão")

col1, col2, col3 = st.columns(3)

col1.metric("Sala", sala)
col2.metric("Filme", filme)
col3.metric("Horário", horario)

st.write(f"**Dia:** {dia}")

# Consultar assentos ocupados
filtro = (
    (reservas["filme"] == filme)
    & (reservas["sala"] == sala)
    & (reservas["dia"] == dia)
    & (reservas["horario"] == horario)
)

ocupados = set(reservas.loc[filtro, "assento"])

# Mapa de assentos
assentos = {f"{f}{n}" for f in "ABCDEF" for n in range(1, 9)}
ocupados &= assentos

# Disponibilidade
total = len(assentos)
quantidade_ocupados = len(ocupados)
disponiveis = total - quantidade_ocupados

col1, col2 = st.columns(2)

col1.metric("Disponíveis", disponiveis)
col2.metric("Ocupados", quantidade_ocupados)

# Mostrar mapa
st.divider()
st.subheader("Mapa de assentos")
st.info("TELA DO CINEMA")

for fileira in "ABCDEF":
    colunas = st.columns(8)

    for numero in range(1, 9):
        assento = f"{fileira}{numero}"

        with colunas[numero - 1]:
            if assento in ocupados:
                st.error(assento)
            else:
                st.success(assento)

st.caption("Vermelho: ocupado | Verde: disponível")
