# Bibliotecas
import streamlit as st
import csv
from pathlib import Path

# Arquivos
PASTA = Path(__file__).resolve().parents[1]
ARQ_FILMES = PASTA / "Dados" / "filme.csv"
ARQ_SESSOES = PASTA / "Dados" / "sessao.csv"
ARQ_LOGO = PASTA / "Assets" / "CineX.png"

def carregar_csv(arquivo):
    with open(arquivo, "r", encoding="utf-8-sig", newline="") as arquivo_csv:
        leitor = csv.DictReader(arquivo_csv)
        return list(leitor), leitor.fieldnames or []

def interface():
    st.set_page_config(page_title="Filmes em Cartaz", page_icon="🎬", layout="wide")

    # Cabeçalho
    if ARQ_LOGO.exists() == True:
        st.image(str(ARQ_LOGO), width=950)

    st.title("🎬 Filmes em Cartaz")
    st.caption("Confira os filmes disponíveis, suas informações e valores dos ingressos.")
    st.divider()

    # Carregar dados
    try:
        filmes, colunas_filmes = carregar_csv(ARQ_FILMES)
        sessoes, colunas_sessoes = carregar_csv(ARQ_SESSOES)
    except FileNotFoundError as erro:
        st.error(f"Arquivo não encontrado: {erro.filename}")
        st.stop()
    except Exception as erro:
        st.error(f"Não foi possível ler os arquivos: {erro}")
        st.stop()

    if {"ID", "Nome", "Gênero", "Classificação", "Duração", "Sinopse", "Valor"}.issubset(colunas_filmes) == False:
        st.error("Verifique as colunas do arquivo filme.csv.")
        st.stop()
    if {"filme", "sala", "sessao", "sessao2", "dia"}.issubset(colunas_sessoes) == False:
        st.error("Verifique as colunas do arquivo sessao.csv.")
        st.stop()

    # Organizar filmes com sessões
    for filme in filmes:
        filme["Nome"] = (filme["Nome"] or "").strip()
        try:
            filme["Valor_numero"] = float((filme["Valor"] or "").replace(",", "."))
        except ValueError:
            filme["Valor_numero"] = None
    for sessao in sessoes:
        sessao["filme"] = (sessao["filme"] or "").strip()
        sessao["sala"] = (sessao["sala"] or "").strip()

    filmes_com_sessao = []
    for filme in filmes:
        tem_sessao = False
        for sessao in sessoes:
            if sessao["filme"] == filme["Nome"]:
                tem_sessao = True
                break
        if tem_sessao == True:
            filmes_com_sessao.append(filme)

    if len(filmes_com_sessao) == 0:
        st.warning("Não existem filmes em cartaz com sessões cadastradas.")
        st.stop()

    salas = set()
    for sessao in sessoes:
        if sessao["sala"] != "":
            salas.add(sessao["sala"])
    col1, col2 = st.columns(2)
    col1.metric("Filmes em cartaz", len(filmes_com_sessao))
    col2.metric("Salas disponíveis", len(salas))
    st.divider()

    # Exibir filmes
    colunas = st.columns(2, gap="large")
    for i, filme in enumerate(filmes_com_sessao):
        with colunas[i % 2]:
            with st.container(border=True):
                st.subheader(f"🎥 {filme['Nome']}")
                st.write(f"**ID:** {filme['ID']}")
                st.write(f"**Gênero:** {filme['Gênero']}")
                st.write(f"**Classificação:** {filme['Classificação']}")
                st.write(f"**Duração:** {filme['Duração']}")
                st.write(f"**Sinopse:** {filme['Sinopse']}")
                if filme["Valor_numero"] != None:
                    valor = f"R$ {filme['Valor_numero']:.2f}".replace(".", ",")
                else:
                    valor = "Não informado"
                st.markdown(f"### 💰 Valor do ingresso: {valor}")
                disponiveis = []
                for sessao in sessoes:
                    if sessao["filme"] == filme["Nome"]:
                        disponiveis.append(sessao)
                with st.expander("📅 Consultar sessões disponíveis"):
                    for sessao in disponiveis:
                        horarios = []
                        for coluna in ["sessao", "sessao2"]:
                            if sessao[coluna].strip() != "":
                                horarios.append(sessao[coluna].strip())
                        st.write(f"**Sala {sessao['sala']}** | **{sessao['dia']}**")
                        st.write("Horários: " + " e ".join(horarios))

    st.divider()
    st.caption("Sistema de Cinema DS | Dados consultados diretamente dos arquivos do sistema.")


interface()
