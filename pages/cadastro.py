
import streamlit as st
import pandas as pd
from pathlib import Path

# =========================================================
# CONFIGURAÇÃO DA PÁGINA
# =========================================================

st.set_page_config(
    page_title="Cadastro de Clientes",
    layout="wide"
)


# =========================================================
# CAMINHOS DOS ARQUIVOS
# =========================================================

PASTA_PROJETO = Path(__file__).resolve().parents[1]

ARQ_FILMES = PASTA_PROJETO / "Dados" / "filme.csv"
ARQ_SESSOES = PASTA_PROJETO / "Dados" / "sessao.csv"
ARQ_RELATORIO = PASTA_PROJETO / "Dados" / "relatorio_assentos.csv"

COLUNAS_RESERVAS = [
    "cliente",
    "filme",
    "sala",
    "dia",
    "horario",
    "assento"
]


# =========================================================
# CABEÇALHO
# =========================================================

st.title("Cadastro de Clientes")
st.caption("Selecione uma sessão e escolha os assentos disponíveis.")
st.divider()


# =========================================================
# VERIFICAR ARQUIVOS
# =========================================================

if not ARQ_FILMES.exists():
    st.error("O arquivo Dados/filme.csv não foi encontrado.")
    st.stop()

if not ARQ_SESSOES.exists():
    st.error("O arquivo Dados/sessao.csv não foi encontrado.")
    st.stop()


# =========================================================
# CARREGAR FILMES E SESSÕES
# =========================================================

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


if "Nome" not in filmes_df.columns:
    st.error("A coluna 'Nome' não existe em filme.csv.")
    st.stop()

colunas_sessao = [
    "filme",
    "sala",
    "sessao",
    "sessao2",
    "dia"
]

if not all(coluna in sessoes_df.columns for coluna in colunas_sessao):
    st.error("Verifique as colunas do arquivo sessao.csv.")
    st.stop()


# Padronizar os textos
filmes_df["Nome"] = filmes_df["Nome"].str.strip()

for coluna in colunas_sessao:
    sessoes_df[coluna] = sessoes_df[coluna].str.strip()


# =========================================================
# CRIAR E CARREGAR RELATÓRIO DE ASSENTOS
# =========================================================

def carregar_reservas():

    ARQ_RELATORIO.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not ARQ_RELATORIO.exists():

        arquivo_antigo = PASTA_PROJETO / "Dados" / "assentos_ocupados.csv"

        if arquivo_antigo.exists():

            try:
                reservas_antigas = pd.read_csv(
                    arquivo_antigo,
                    encoding="utf-8-sig",
                    dtype=str
                ).fillna("")

                if len(reservas_antigas.columns) == 6:
                    reservas_antigas.columns = COLUNAS_RESERVAS
                    reservas_antigas = reservas_antigas[COLUNAS_RESERVAS]

                else:
                    reservas_antigas = pd.DataFrame(
                        columns=COLUNAS_RESERVAS
                    )

            except Exception:
                reservas_antigas = pd.DataFrame(
                    columns=COLUNAS_RESERVAS
                )

        else:
            reservas_antigas = pd.DataFrame(
                columns=COLUNAS_RESERVAS
            )

        reservas_antigas.to_csv(
            ARQ_RELATORIO,
            index=False,
            encoding="utf-8-sig"
        )

    try:
        reservas = pd.read_csv(
            ARQ_RELATORIO,
            encoding="utf-8-sig",
            dtype=str,
            keep_default_na=False
        )

    except pd.errors.EmptyDataError:
        reservas = pd.DataFrame(columns=COLUNAS_RESERVAS)

    if list(reservas.columns) != COLUNAS_RESERVAS:

        if len(reservas.columns) == 6:
            reservas.columns = COLUNAS_RESERVAS
        else:
            raise ValueError(
                "O relatorio_assentos.csv precisa ter as seis colunas: "
                + ", ".join(COLUNAS_RESERVAS)
            )

    for coluna in COLUNAS_RESERVAS:
        reservas[coluna] = reservas[coluna].astype(str).str.strip()

    reservas = reservas[
        reservas["assento"].str.fullmatch(
            r"[A-F][1-8]",
            na=False
        )
    ]

    reservas = reservas.drop_duplicates(
        subset=[
            "filme",
            "sala",
            "dia",
            "horario",
            "assento"
        ],
        keep="first"
    )

    return reservas[COLUNAS_RESERVAS]


try:
    reservas_df = carregar_reservas()

except Exception as erro:
    st.error(f"Erro ao acessar o relatório de assentos: {erro}")
    st.stop()


# Mostrar confirmação após atualização da página
mensagem_reserva = st.session_state.pop(
    "cadastro_mensagem_reserva",
    None
)

if mensagem_reserva:
    st.success(mensagem_reserva)


# =========================================================
# DADOS DO CLIENTE
# =========================================================

st.subheader("1. Dados do cliente")

nome_cliente = st.text_input(
    "Nome do cliente",
    placeholder="Digite o nome completo",
    key="cadastro_nome_v4"
)


# =========================================================
# ESCOLHA DO FILME, SALA, DIA E HORÁRIO
# =========================================================

filmes_com_sessao = set(sessoes_df["filme"].tolist())

lista_filmes = [
    filme
    for filme in filmes_df["Nome"].drop_duplicates().tolist()
    if filme and filme in filmes_com_sessao
]

if not lista_filmes:
    st.warning("Nenhum filme possui sessões cadastradas.")
    st.stop()


col_filme, col_sala, col_dia, col_horario = st.columns(
    [2.2, 0.8, 1.2, 1]
)

with col_filme:
    filme = st.selectbox(
        "Filme",
        lista_filmes,
        key="cadastro_filme_v4"
    )

dados_filme = sessoes_df[
    sessoes_df["filme"] == filme
]

salas = (
    dados_filme.loc[dados_filme["sala"] != "", "sala"]
    .drop_duplicates()
    .tolist()
)

if not salas:
    st.warning("Não existem salas cadastradas para este filme.")
    st.stop()

with col_sala:
    sala = st.selectbox(
        "Sala",
        salas,
        key=f"cadastro_sala_v4_{filme}"
    )

dados_sala = dados_filme[
    dados_filme["sala"] == sala
]

dias = (
    dados_sala.loc[dados_sala["dia"] != "", "dia"]
    .drop_duplicates()
    .tolist()
)

if not dias:
    st.warning("Não existem dias cadastrados para esta sala.")
    st.stop()

with col_dia:
    dia = st.selectbox(
        "Dia",
        dias,
        key=f"cadastro_dia_v4_{filme}_{sala}"
    )

dados_dia = dados_sala[
    dados_sala["dia"] == dia
]

horarios = []

for _, linha in dados_dia.iterrows():

    for coluna in ["sessao", "sessao2"]:

        horario_linha = str(linha[coluna]).strip()

        if horario_linha and horario_linha.lower() != "nan":
            horarios.append(horario_linha)

horarios = sorted(set(horarios))

if not horarios:
    st.warning("Não existem horários cadastrados para este dia.")
    st.stop()

with col_horario:
    horario = st.selectbox(
        "Horário",
        horarios,
        key=f"cadastro_horario_v4_{filme}_{sala}_{dia}"
    )


# =========================================================
# IDENTIFICAR A SESSÃO
# =========================================================

sessao_atual = f"{filme}|{sala}|{dia}|{horario}"

if st.session_state.get("cadastro_sessao_v4") != sessao_atual:

    st.session_state["cadastro_sessao_v4"] = sessao_atual
    st.session_state["cadastro_assentos_v4"] = []

if "cadastro_assentos_v4" not in st.session_state:
    st.session_state["cadastro_assentos_v4"] = []


# Consultar os assentos ocupados
reservas_sessao = reservas_df[
    (reservas_df["filme"] == filme)
    & (reservas_df["sala"] == sala)
    & (reservas_df["dia"] == dia)
    & (reservas_df["horario"] == horario)
]

ocupados = set(reservas_sessao["assento"].tolist())

# Remover assentos que já estejam ocupados
selecionados = [
    assento
    for assento in st.session_state["cadastro_assentos_v4"]
    if assento not in ocupados
]

st.session_state["cadastro_assentos_v4"] = selecionados


# =========================================================
# MAPA DE ASSENTOS
# =========================================================

st.divider()
st.subheader("2. Escolha seus assentos")

# Tela do cinema
col_tela_esq, col_tela_centro, col_tela_dir = st.columns([1, 3, 1])

with col_tela_centro:
    with st.container(border=True):
        st.markdown("**TELA DO CINEMA**")


# Seis fileiras com oito assentos
for fileira in "ABCDEF":

    colunas = st.columns(8, gap="small")

    for numero in range(1, 9):

        assento = f"{fileira}{numero}"

        with colunas[numero - 1]:

            if assento in ocupados:

                st.button(
                    assento,
                    key=f"ocupado_v4_{sessao_atual}_{assento}",
                    disabled=True,
                    use_container_width=True
                )

            else:

                esta_selecionado = assento in selecionados

                if st.button(
                    assento,
                    key=f"assento_v4_{sessao_atual}_{assento}",
                    type="primary" if esta_selecionado else "secondary",
                    use_container_width=True
                ):

                    if esta_selecionado:
                        selecionados.remove(assento)
                    else:
                        selecionados.append(assento)

                    st.session_state["cadastro_assentos_v4"] = selecionados
                    st.rerun()


# =========================================================
# RESUMO DOS ASSENTOS
# =========================================================

st.divider()
st.subheader("3. Resumo da reserva")

col_resumo, col_quantidade = st.columns([3, 1])

with col_resumo:

    st.write(f"**Cliente:** {nome_cliente.strip() or 'Não informado'}")
    st.write(f"**Filme:** {filme}")
    st.write(f"**Sala:** {sala}")
    st.write(f"**Dia:** {dia}")
    st.write(f"**Horário:** {horario}")

    if selecionados:
        st.write("**Assentos:** " + ", ".join(sorted(selecionados)))
    else:
        st.write("**Assentos:** Nenhum selecionado")


with col_quantidade:

    st.metric("Selecionados", len(selecionados))
    st.metric("Ocupados", len(ocupados))
    st.metric("Disponíveis", 48 - len(ocupados))


# =========================================================
# CONFIRMAR RESERVA
# =========================================================

st.divider()

if st.button(
    "Confirmar reserva",
    type="primary",
    use_container_width=True
):

    if not nome_cliente.strip():

        st.warning("Digite o nome do cliente.")

    elif not selecionados:

        st.warning("Selecione pelo menos um assento.")

    else:

        # Consultar novamente antes de gravar
        try:
            reservas_atualizadas = carregar_reservas()

        except Exception as erro:
            st.error(f"Não foi possível verificar as reservas: {erro}")
            st.stop()

        reservas_da_sessao = reservas_atualizadas[
            (reservas_atualizadas["filme"] == filme)
            & (reservas_atualizadas["sala"] == sala)
            & (reservas_atualizadas["dia"] == dia)
            & (reservas_atualizadas["horario"] == horario)
        ]

        ocupados_agora = set(
            reservas_da_sessao["assento"].tolist()
        )

        conflitos = sorted(
            set(selecionados) & ocupados_agora
        )

        if conflitos:

            st.error(
                "Estes assentos já foram reservados: "
                + ", ".join(conflitos)
            )

            st.session_state["cadastro_assentos_v4"] = []
            st.rerun()

        else:

            novas_reservas = pd.DataFrame(
                [
                    {
                        "cliente": nome_cliente.strip(),
                        "filme": filme,
                        "sala": sala,
                        "dia": dia,
                        "horario": horario,
                        "assento": assento
                    }
                    for assento in selecionados
                ],
                columns=COLUNAS_RESERVAS
            )

            reservas_final = pd.concat(
                [reservas_atualizadas, novas_reservas],
                ignore_index=True
            )

            reservas_final.to_csv(
                ARQ_RELATORIO,
                index=False,
                encoding="utf-8-sig"
            )

            st.session_state["cadastro_mensagem_reserva"] = (
                "Reserva realizada com sucesso! Assentos: "
                + ", ".join(sorted(selecionados))
            )

            st.session_state["cadastro_assentos_v4"] = []

            st.rerun()
