#bibliotecas
import streamlit as st

#Titulo
st.title("*Relatório geral*")

<<<<<<< HEAD
=======

import streamlit as st
import pandas as pd
from pathlib import Path

# =========================================================
# CONFIGURAÇÃO
# =========================================================

st.set_page_config(
    page_title="Relatório Geral",
    page_icon="📊",
    layout="wide"
)

PASTA_PROJETO = Path(__file__).resolve().parents[1]
PASTA_DADOS = PASTA_PROJETO / "Dados"

ARQ_FILMES = PASTA_DADOS / "filme.csv"
ARQ_SESSOES = PASTA_DADOS / "sessao.csv"
ARQ_RESERVAS = PASTA_DADOS / "relatorio_assentos.csv"
ARQ_RECEITA = PASTA_DADOS / "receita.csv"

COLUNAS_RESERVAS = [
    "cliente", "filme", "sala", "dia", "horario", "assento"
]

COLUNAS_RECEITA = [
    "id_compra", "cliente", "filme", "sala", "dia",
    "horario", "assentos", "quantidade", "valor_unitario",
    "valor_total", "forma_pagamento", "status", "data_compra"
]

# =========================================================
# FUNÇÕES
# =========================================================

def carregar_csv(caminho, colunas=None):
    if not caminho.exists() or caminho.stat().st_size == 0:
        return pd.DataFrame(columns=colunas or [])

    try:
        return pd.read_csv(
            caminho,
            encoding="utf-8-sig",
            dtype=str,
            keep_default_na=False
        )
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=colunas or [])


def formatar_reais(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def normalizar_textos(df, colunas):
    for coluna in colunas:
        if coluna in df.columns:
            df[coluna] = df[coluna].astype(str).str.strip()
    return df


# =========================================================
# CABEÇALHO
# =========================================================

st.title("📊 Relatório Geral do Cinema")
st.caption(
    "Acompanhe os filmes em cartaz, os clientes, "
    "as reservas e os valores das compras."
)

st.divider()

# =========================================================
# VERIFICAR ARQUIVOS
# =========================================================

arquivos_obrigatorios = [
    (ARQ_FILMES, "filme.csv"),
    (ARQ_SESSOES, "sessao.csv")
]

for caminho, nome in arquivos_obrigatorios:
    if not caminho.exists():
        st.error(f"O arquivo Dados/{nome} não foi encontrado.")
        st.stop()

# =========================================================
# CARREGAR DADOS
# =========================================================

try:
    filmes_df = carregar_csv(ARQ_FILMES)
    sessoes_df = carregar_csv(ARQ_SESSOES)
    reservas_df = carregar_csv(ARQ_RESERVAS, COLUNAS_RESERVAS)
    receita_df = carregar_csv(ARQ_RECEITA, COLUNAS_RECEITA)

except Exception as erro:
    st.error(f"Erro ao carregar os dados: {erro}")
    st.stop()

# =========================================================
# VALIDAR COLUNAS
# =========================================================

if not {"Nome", "Gênero", "Classificação", "Duração", "Sinopse", "Valor"}.issubset(filmes_df.columns):
    st.error("Verifique as colunas do arquivo filme.csv.")
    st.stop()

if not {"filme", "sala", "sessao", "sessao2", "dia"}.issubset(sessoes_df.columns):
    st.error("Verifique as colunas do arquivo sessao.csv.")
    st.stop()

if not all(coluna in reservas_df.columns for coluna in COLUNAS_RESERVAS):
    st.error("Verifique as colunas do arquivo relatorio_assentos.csv.")
    st.stop()

# =========================================================
# PADRONIZAR DADOS
# =========================================================

filmes_df = normalizar_textos(
    filmes_df,
    ["Nome", "Gênero", "Classificação", "Duração", "Sinopse", "Valor"]
)

sessoes_df = normalizar_textos(
    sessoes_df,
    ["filme", "sala", "sessao", "sessao2", "dia"]
)

reservas_df = normalizar_textos(
    reservas_df,
    COLUNAS_RESERVAS
)

if not receita_df.empty:
    receita_df = normalizar_textos(
        receita_df,
        COLUNAS_RECEITA
    )

filmes_df["Valor"] = pd.to_numeric(
    filmes_df["Valor"].str.replace(",", ".", regex=False),
    errors="coerce"
)

# =========================================================
# FILMES EM CARTAZ
# =========================================================

st.header("🎬 1. Filmes em cartaz")

filmes_com_sessao = sessoes_df["filme"].dropna().unique().tolist()

filmes_cartaz = filmes_df[
    filmes_df["Nome"].isin(filmes_com_sessao)
].copy()

if filmes_cartaz.empty:
    st.warning("Não existem filmes em cartaz com sessões cadastradas.")
else:
    st.write(
        f"Atualmente existem **{len(filmes_cartaz)} filmes** "
        "com sessões cadastradas."
    )

    colunas_filmes = st.columns(2)

    for indice, (_, filme) in enumerate(filmes_cartaz.iterrows()):
        with colunas_filmes[indice % 2]:
            with st.container(border=True):
                st.subheader(f"🎥 {filme['Nome']}")

                st.write(f"**Gênero:** {filme['Gênero']}")
                st.write(f"**Classificação:** {filme['Classificação']}")
                st.write(f"**Duração:** {filme['Duração']}")

                st.write(f"**Valor do ingresso:** {formatar_reais(filme['Valor'])}")

                st.caption(f"Sinopse: {filme['Sinopse']}")

    tabela_filmes = filmes_cartaz[
        ["ID", "Nome", "Gênero", "Classificação", "Duração", "Valor"]
    ].copy()

    tabela_filmes["Valor"] = tabela_filmes["Valor"].apply(
        lambda valor: formatar_reais(valor) if pd.notna(valor) else "Não informado"
    )

    with st.expander("Ver tabela completa dos filmes"):
        st.dataframe(
            tabela_filmes,
            use_container_width=True,
            hide_index=True
        )

# =========================================================
# DADOS DAS RESERVAS DOS CLIENTES
# =========================================================

st.divider()
st.header("👤 2. Clientes e reservas")

if reservas_df.empty:
    st.info("Ainda não existem reservas registradas.")
    reservas_agrupadas = pd.DataFrame()

else:
    # Agrupar os assentos de cada cliente na mesma sessão
    reservas_agrupadas = (
        reservas_df
        .groupby(
            ["cliente", "filme", "sala", "dia", "horario"],
            dropna=False
        )["assento"]
        .apply(lambda lista: sorted(set(lista)))
        .reset_index()
    )

    reservas_agrupadas["Assentos"] = reservas_agrupadas["assento"].apply(
        lambda lista: ", ".join(lista)
    )

    reservas_agrupadas["Quantidade"] = reservas_agrupadas["assento"].apply(
        len
    )

    reservas_agrupadas = reservas_agrupadas.rename(
        columns={
            "cliente": "Cliente",
            "filme": "Filme",
            "sala": "Sala",
            "dia": "Dia",
            "horario": "Horário"
        }
    )

    # Identificar quais reservas possuem pagamento confirmado
    reservas_agrupadas["Status"] = "Reserva registrada"

    if not receita_df.empty and "status" in receita_df.columns:

        compras_confirmadas = receita_df[
            receita_df["status"].str.lower() == "compra confirmada"
        ]

        for indice, reserva in reservas_agrupadas.iterrows():

            assentos_reserva = reserva["Assentos"]

            for _, compra in compras_confirmadas.iterrows():

                assentos_compra = ", ".join(
                    sorted(
                        [
                            assento.strip()
                            for assento in compra["assentos"].split(",")
                            if assento.strip()
                        ]
                    )
                )

                mesma_reserva = (
                    compra["cliente"] == reserva["Cliente"]
                    and compra["filme"] == reserva["Filme"]
                    and compra["sala"] == reserva["Sala"]
                    and compra["dia"] == reserva["Dia"]
                    and compra["horario"] == reserva["Horário"]
                    and assentos_compra == assentos_reserva
                )

                if mesma_reserva:
                    reservas_agrupadas.at[indice, "Status"] = "Compra confirmada"
                    break

    # Filtro por cliente
    clientes = sorted(
        reservas_agrupadas["Cliente"].dropna().unique().tolist()
    )

    filtro_cliente = st.selectbox(
        "Filtrar por cliente:",
        ["Todos os clientes"] + clientes,
        key="filtro_cliente_relatorio"
    )

    if filtro_cliente != "Todos os clientes":
        reservas_exibicao = reservas_agrupadas[
            reservas_agrupadas["Cliente"] == filtro_cliente
        ].copy()
    else:
        reservas_exibicao = reservas_agrupadas.copy()

    st.dataframe(
        reservas_exibicao[
            [
                "Cliente",
                "Filme",
                "Sala",
                "Dia",
                "Horário",
                "Assentos",
                "Quantidade",
                "Status"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

# =========================================================
# RESUMO DE RESERVAS
# =========================================================

st.divider()
st.subheader("Resumo dos clientes")

if reservas_df.empty:
    total_clientes = 0
    total_assentos = 0
    total_reservas = 0
else:
    total_clientes = reservas_df["cliente"].nunique()
    total_assentos = len(reservas_df)

    total_reservas = len(reservas_agrupadas)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Clientes registrados", total_clientes)

with col2:
    st.metric("Reservas realizadas", total_reservas)

with col3:
    st.metric("Assentos reservados", total_assentos)

# =========================================================
# RESUMO FINANCEIRO
# =========================================================

st.divider()
st.header("💰 3. Resumo financeiro")

if receita_df.empty:
    st.info(
        "Ainda não existem compras registradas em receita.csv. "
        "Os valores dos filmes estão disponíveis na seção de filmes em cartaz."
    )

else:
    if "valor_total" not in receita_df.columns:
        st.warning("A coluna valor_total não existe em receita.csv.")
    else:
        receita_df["valor_total_num"] = pd.to_numeric(
            receita_df["valor_total"].str.replace(",", ".", regex=False),
            errors="coerce"
        ).fillna(0)

        compras_confirmadas = receita_df[
            receita_df["status"].str.lower() == "compra confirmada"
        ].copy()

        valor_arrecadado = compras_confirmadas["valor_total_num"].sum()

        quantidade_compras = len(compras_confirmadas)

        quantidade_ingressos = pd.to_numeric(
            compras_confirmadas["quantidade"],
            errors="coerce"
        ).fillna(0).sum()

        col4, col5, col6 = st.columns(3)

        with col4:
            st.metric(
                "Compras confirmadas",
                int(quantidade_compras)
            )

        with col5:
            st.metric(
                "Ingressos vendidos",
                int(quantidade_ingressos)
            )

        with col6:
            st.metric(
                "Total arrecadado",
                formatar_reais(valor_arrecadado)
            )

        st.subheader("Histórico de compras")

        if compras_confirmadas.empty:
            st.info("Ainda não existem compras confirmadas.")
        else:
            historico = compras_confirmadas[
                [
                    "cliente",
                    "filme",
                    "sala",
                    "dia",
                    "horario",
                    "assentos",
                    "quantidade",
                    "valor_total",
                    "forma_pagamento",
                    "data_compra"
                ]
            ].copy()

            historico = historico.rename(
                columns={
                    "cliente": "Cliente",
                    "filme": "Filme",
                    "sala": "Sala",
                    "dia": "Dia",
                    "horario": "Horário",
                    "assentos": "Assentos",
                    "quantidade": "Ingressos",
                    "valor_total": "Valor total",
                    "forma_pagamento": "Pagamento",
                    "data_compra": "Data da compra"
                }
            )

            historico["Valor total"] = historico["Valor total"].apply(
                lambda valor: formatar_reais(
                    float(str(valor).replace(",", "."))
                )
            )

            st.dataframe(
                historico,
                use_container_width=True,
                hide_index=True
            )

# =========================================================
# FIM DO RELATÓRIO
# =========================================================

st.divider()

st.caption(
    "Sistema de Cinema DS | Relatório gerado a partir dos arquivos "
    "filme.csv, sessao.csv, relatorio_assentos.csv e receita.csv."
)
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
