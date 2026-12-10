# Bibliotecas
import streamlit as st
import pandas as pd
from pathlib import Path

# Arquivos
PASTA = Path(__file__).resolve().parents[1]
DADOS = PASTA / "Dados"
ARQUIVOS = {nome: DADOS / f"{nome}.csv" for nome in ["filme", "sessao", "relatorio_assentos", "receita"]}
COLUNAS_RESERVAS = ["cliente", "filme", "sala", "dia", "horario", "assento"]
CAPACIDADE = 48

st.set_page_config(page_title="Relatório Geral", page_icon="📊", layout="wide")


# Funções
def carregar(arquivo, colunas=None):
    if not arquivo.exists() or not arquivo.stat().st_size:
        return pd.DataFrame(columns=colunas or [])
    try:
        return pd.read_csv(arquivo, dtype=str, encoding="utf-8-sig").fillna("")
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=colunas or [])


def reais(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def numero(coluna):
    return pd.to_numeric(coluna.astype(str).str.replace(",", ".", regex=False), errors="coerce").fillna(0)


# Carregar dados
st.title("📊 Relatório Geral do Cinema")
st.caption("Acompanhe ocupação das sessões, ingressos vendidos e faturamento.")
st.divider()

try:
    filmes = carregar(ARQUIVOS["filme"])
    sessoes = carregar(ARQUIVOS["sessao"])
    reservas = carregar(ARQUIVOS["relatorio_assentos"], COLUNAS_RESERVAS)
    receita = carregar(ARQUIVOS["receita"])
except Exception as erro:
    st.error(f"Erro ao carregar os dados: {erro}")
    st.stop()

if not {"Nome", "Valor"}.issubset(filmes.columns):
    st.error("Verifique as colunas do arquivo filme.csv.")
    st.stop()
if not {"filme", "sala", "sessao", "sessao2", "dia"}.issubset(sessoes.columns):
    st.error("Verifique as colunas do arquivo sessao.csv.")
    st.stop()
if not set(COLUNAS_RESERVAS).issubset(reservas.columns):
    st.error("Verifique as colunas do arquivo relatorio_assentos.csv.")
    st.stop()

for df, colunas in [
    (filmes, ["Nome", "Gênero", "Classificação", "Duração", "Sinopse", "Valor"]),
    (sessoes, ["filme", "sala", "sessao", "sessao2", "dia"]),
    (reservas, COLUNAS_RESERVAS)
]:
    for coluna in colunas:
        df[coluna] = df[coluna].astype(str).str.strip()

# Garantir colunas das compras antigas
for coluna in [
    "cliente", "filme", "sala", "dia", "horario", "assentos", "quantidade",
    "quantidade_inteira", "quantidade_meia", "valor_total", "valor_bilheteria",
    "valor_bomboniere", "valor_bomboniere_bruto", "desconto_bomboniere",
    "bomboniere", "forma_pagamento", "status", "data_compra"
]:
    if coluna not in receita.columns:
        receita[coluna] = ""

if not receita.empty:
    receita["valor_total_num"] = numero(receita["valor_total"])
    receita["valor_bilheteria_num"] = numero(receita["valor_bilheteria"])
    receita["valor_bomboniere_num"] = numero(receita["valor_bomboniere"])
    # Compras antigas registravam o total apenas como valor_total.
    antigas = receita["valor_bilheteria"].astype(str).str.strip().eq("")
    receita.loc[antigas, "valor_bilheteria_num"] = receita.loc[antigas, "valor_total_num"]
    receita["quantidade_num"] = numero(receita["quantidade"])
    receita["inteiras_num"] = numero(receita["quantidade_inteira"])
    receita["meias_num"] = numero(receita["quantidade_meia"])
else:
    for coluna in ["valor_total_num", "valor_bilheteria_num", "valor_bomboniere_num",
                   "quantidade_num", "inteiras_num", "meias_num"]:
        receita[coluna] = pd.Series(dtype=float)

# Resumo geral + filtros mini no item 1
st.divider()
st.header("💰 1. Faturamento")

# Mini filtros apenas para o faturamento
with st.expander("🔎 Filtros do faturamento", expanded=False):
    f1, f2, f3 = st.columns(3)
    f4, f5 = st.columns(2)
    clientes = ["Todos"] + sorted(v for v in receita["cliente"].unique() if v)
    lista_filmes = ["Todos"] + sorted(set(receita["filme"].tolist()) | set(filmes["Nome"].tolist()))
    dias = ["Todos"] + sorted(set(receita["dia"].tolist()) | set(sessoes["dia"].tolist()))
    salas = ["Todas"] + sorted(set(receita["sala"].tolist()) | set(sessoes["sala"].tolist()))
    pagamentos = ["Todos"] + sorted(v for v in receita["forma_pagamento"].unique() if v)
    with f1:
        filtro_cliente = st.selectbox("Cliente", clientes, key="fat_cliente")
    with f2:
        filtro_filme = st.selectbox("Filme", lista_filmes, key="fat_filme")
    with f3:
        filtro_dia = st.selectbox("Dia", dias, key="fat_dia")
    with f4:
        filtro_sala = st.selectbox("Sala", salas, key="fat_sala")
    with f5:
        filtro_pagamento = st.selectbox("Forma de pagamento", pagamentos, key="fat_pagamento")

compras = receita.copy()
if not compras.empty:
    compras = compras[compras["status"].str.lower() == "compra confirmada"]
    for coluna, valor, todos in [
        ("cliente", filtro_cliente, "Todos"), ("filme", filtro_filme, "Todos"),
        ("dia", filtro_dia, "Todos"), ("sala", filtro_sala, "Todas"),
        ("forma_pagamento", filtro_pagamento, "Todos")
    ]:
        if valor != todos:
            compras = compras[compras[coluna] == valor]
bilheteria = compras["valor_bilheteria_num"].sum()
bomboniere = compras["valor_bomboniere_num"].sum()
total = compras["valor_total_num"].sum()
ingressos = int(compras["quantidade_num"].sum())
inteiras = int(compras["inteiras_num"].sum())
meias = int(compras["meias_num"].sum())
descontos = numero(compras["desconto_bomboniere"]).sum()

m1, m2, m3, m4 = st.columns(4)
m1.metric("Ingressos vendidos", ingressos)
m2.metric("Bilheteria", reais(bilheteria))
m3.metric("Bomboniere", reais(bomboniere))
m4.metric("Faturamento total", reais(total))

m5, m6, m7 = st.columns(3)
m5.metric("Inteiras", inteiras)
m6.metric("Meias-entradas", meias)
m7.metric("Descontos concedidos", reais(descontos))
st.caption("Compras antigas continuam no relatório; quando não possuem a divisão entre inteira e meia ou os valores da bomboniere, esses campos aparecem como zero/não informados.")

# Ocupação por sessão
st.divider()
st.header("🎟️ 2. Ocupação por sessão")
sessoes_lista = []
for _, linha in sessoes.iterrows():
    for horario in [linha["sessao"], linha["sessao2"]]:
        if horario:
            sessoes_lista.append({
                "Filme": linha["filme"], "Sala": linha["sala"],
                "Dia": linha["dia"], "Horário": horario
            })
ocupacao = pd.DataFrame(sessoes_lista).drop_duplicates()
if not ocupacao.empty:
    dados_ocupacao = []
    for _, sessao in ocupacao.iterrows():
        filtro = (
            (reservas["filme"] == sessao["Filme"]) &
            (reservas["sala"] == sessao["Sala"]) &
            (reservas["dia"] == sessao["Dia"]) &
            (reservas["horario"] == sessao["Horário"])
        )
        quantidade = reservas.loc[filtro, "assento"].nunique()
        dados_ocupacao.append({
            **sessao.to_dict(), "Ocupados": quantidade,
            "Disponíveis": max(CAPACIDADE - quantidade, 0),
            "Ocupação (%)": round(quantidade / CAPACIDADE * 100, 1)
        })
    tabela_ocupacao = pd.DataFrame(dados_ocupacao)
    st.dataframe(tabela_ocupacao, use_container_width=True, hide_index=True)
else:
    st.info("Nenhuma sessão encontrada.")

# Histórico de compras (sem os filtros do faturamento)
st.divider()
st.header("🧾 3. Histórico de compras")
todas_compras = receita.copy()
if not todas_compras.empty:
    todas_compras = todas_compras[todas_compras["status"].str.lower() == "compra confirmada"]
if todas_compras.empty:
    st.info("Nenhuma compra confirmada.")
else:
    historico = todas_compras[[
        "cliente", "filme", "sala", "dia", "horario", "assentos",
        "quantidade", "quantidade_inteira", "quantidade_meia", "bomboniere",
        "valor_bilheteria_num", "valor_bomboniere_num", "desconto_bomboniere",
        "valor_total_num", "forma_pagamento", "data_compra"
    ]].copy()
    historico.columns = [
        "Cliente", "Filme", "Sala", "Dia", "Horário", "Assentos",
        "Ingressos", "Inteiras", "Meias", "Itens da bomboniere",
        "Bilheteria", "Bomboniere", "Desconto", "Total", "Pagamento", "Data"
    ]
    for coluna in ["Bilheteria", "Bomboniere", "Total"]:
        historico[coluna] = historico[coluna].map(reais)
    historico["Desconto"] = numero(todas_compras["desconto_bomboniere"]).map(reais).values
    st.dataframe(historico, use_container_width=True, hide_index=True)

st.divider()
st.caption("Sistema de Cinema DS | Relatório calculado a partir dos arquivos da pasta Dados.")
