# Bibliotecas
import streamlit as st
import csv
from pathlib import Path

# Caminhos dos arquivos
PASTA_DADOS = Path(__file__).resolve().parents[1] / "Dados"
ARQ_SESSOES = PASTA_DADOS / "sessao.csv"
ARQ_RESERVAS = PASTA_DADOS / "relatorio_assentos.csv"

def carregar_csv(arquivo):
    with open(arquivo, "r", encoding="utf-8-sig", newline="") as arquivo_csv:
        leitor = csv.DictReader(arquivo_csv)
        return list(leitor), leitor.fieldnames or []

def interface():
    # Título
    st.title("Gerenciamento de Sessões")
    st.caption("Consulte as salas, horários e assentos disponíveis.")
    st.divider()

    # Carregar informações
    try:
        sessoes, col_sessoes_arquivo = carregar_csv(ARQ_SESSOES)
        reservas, col_reservas_arquivo = carregar_csv(ARQ_RESERVAS)
        col_sessoes = ["filme", "sala", "sessao", "sessao2", "dia"]
        col_reservas = ["filme", "sala", "dia", "horario", "assento"]
        if all(c in col_sessoes_arquivo for c in col_sessoes) == False:
            st.error("Colunas inválidas no arquivo de sessões.")
            st.stop()
        if all(c in col_reservas_arquivo for c in col_reservas) == False:
            st.error("Colunas inválidas no relatório de assentos.")
            st.stop()
        for linha in sessoes:
            for coluna in col_sessoes:
                linha[coluna] = (linha[coluna] or "").strip()
        for linha in reservas:
            for coluna in col_reservas:
                linha[coluna] = (linha[coluna] or "").strip()
    except FileNotFoundError:
        st.error("Arquivo não encontrado na pasta Dados.")
        st.stop()
    except Exception as erro:
        st.error(f"Erro ao carregar dados: {erro}")
        st.stop()

    # Escolher sala
    salas = sorted(set(linha["sala"] for linha in sessoes))
    if len(salas) == 0:
        st.warning("Nenhuma sala cadastrada.")
        st.stop()
    sala = st.selectbox("Escolha a sala:", salas)
    dados_sala = []
    for linha in sessoes:
        if linha["sala"] == sala:
            dados_sala.append(linha)

    # Escolher filme
    filmes = sorted(set(linha["filme"] for linha in dados_sala))
    if len(filmes) == 0:
        st.warning("Nenhum filme encontrado.")
        st.stop()
    filme = st.selectbox("Filme:", filmes)
    dados_filme = []
    for linha in dados_sala:
        if linha["filme"] == filme:
            dados_filme.append(linha)

    # Escolher dia
    dias = sorted(set(linha["dia"] for linha in dados_filme))
    if len(dias) == 0:
        st.warning("Nenhum dia disponível.")
        st.stop()
    dia = st.selectbox("Dia:", dias)
    dados_dia = []
    for linha in dados_filme:
        if linha["dia"] == dia:
            dados_dia.append(linha)

    # Escolher horário
    horarios = []
    for linha in dados_dia:
        if linha["sessao"] != "":
            horarios.append(linha["sessao"])
        if linha["sessao2"] != "":
            horarios.append(linha["sessao2"])
    horarios = sorted(set(horarios))
    if len(horarios) == 0:
        st.warning("Nenhum horário disponível.")
        st.stop()
    horario = st.selectbox("Horário:", horarios)

    st.divider()
    st.subheader("Informações da sessão")
    col1, col2, col3 = st.columns(3)
    col1.metric("Sala", sala)
    col2.metric("Filme", filme)
    col3.metric("Horário", horario)
    st.write(f"**Dia:** {dia}")

    # Consultar assentos ocupados
    ocupados = set()
    for reserva in reservas:
        if (reserva["filme"] == filme and reserva["sala"] == sala
                and reserva["dia"] == dia and reserva["horario"] == horario):
            ocupados.add(reserva["assento"])

    # Mapa de assentos
    assentos = {f"{f}{n}" for f in "ABCDEF" for n in range(1, 9)}
    ocupados = ocupados.intersection(assentos)
    total = len(assentos)
    quantidade_ocupados = len(ocupados)
    disponiveis = total - quantidade_ocupados
    col1, col2 = st.columns(2)
    col1.metric("Disponíveis", disponiveis)
    col2.metric("Ocupados", quantidade_ocupados)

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


interface()
