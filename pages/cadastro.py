
import streamlit as st
import pandas as pd
from pathlib import Path
<<<<<<< HEAD

# =========================================================
# CONFIGURAÇÃO DA PÁGINA
=======
from datetime import datetime
import hashlib

# =========================================================
# CONFIGURAÇÃO
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
# =========================================================

st.set_page_config(
    page_title="Cadastro de Clientes",
    layout="wide"
)

<<<<<<< HEAD

# =========================================================
# CAMINHOS DOS ARQUIVOS
# =========================================================

PASTA_PROJETO = Path(__file__).resolve().parents[1]

ARQ_FILMES = PASTA_PROJETO / "Dados" / "filme.csv"
ARQ_SESSOES = PASTA_PROJETO / "Dados" / "sessao.csv"
ARQ_RELATORIO = PASTA_PROJETO / "Dados" / "relatorio_assentos.csv"

COLUNAS_RESERVAS = [
=======
PASTA_PROJETO = Path(__file__).resolve().parents[1]
PASTA_DADOS = PASTA_PROJETO / "Dados"

ARQ_FILMES = PASTA_DADOS / "filme.csv"
ARQ_SESSOES = PASTA_DADOS / "sessao.csv"
ARQ_RELATORIO = PASTA_DADOS / "relatorio_assentos.csv"
ARQ_RECEITA = PASTA_DADOS / "receita.csv"

COLUNAS_RESERVAS = [
    "cliente", "filme", "sala", "dia", "horario", "assento"
]

COLUNAS_RECEITA = [
    "id_compra",
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
    "cliente",
    "filme",
    "sala",
    "dia",
    "horario",
<<<<<<< HEAD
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
=======
    "assentos",
    "quantidade",
    "valor_unitario",
    "valor_total",
    "forma_pagamento",
    "status",
    "data_compra"
]

# =========================================================
# ESTADOS DA PÁGINA
# =========================================================

if "etapa_cadastro" not in st.session_state:
    st.session_state["etapa_cadastro"] = "cadastro"

if "cadastro_assentos_v4" not in st.session_state:
    st.session_state["cadastro_assentos_v4"] = []

if "cadastro_sessao_v4" not in st.session_state:
    st.session_state["cadastro_sessao_v4"] = ""

if "dados_pagamento" not in st.session_state:
    st.session_state["dados_pagamento"] = None

# =========================================================
# FUNÇÕES
# =========================================================

def carregar_csv(caminho, colunas=None):
    if not caminho.exists() or caminho.stat().st_size == 0:
        return pd.DataFrame(columns=colunas or [])

    try:
        return pd.read_csv(
            caminho,
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
            encoding="utf-8-sig",
            dtype=str,
            keep_default_na=False
        )
<<<<<<< HEAD

    except pd.errors.EmptyDataError:
        reservas = pd.DataFrame(columns=COLUNAS_RESERVAS)

    if list(reservas.columns) != COLUNAS_RESERVAS:

=======
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=colunas or [])


def carregar_reservas():
    PASTA_DADOS.mkdir(parents=True, exist_ok=True)

    if not ARQ_RELATORIO.exists():
        reservas = pd.DataFrame(columns=COLUNAS_RESERVAS)
        reservas.to_csv(
            ARQ_RELATORIO,
            index=False,
            encoding="utf-8-sig"
        )
        return reservas

    reservas = carregar_csv(ARQ_RELATORIO, COLUNAS_RESERVAS)

    if list(reservas.columns) != COLUNAS_RESERVAS:
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
        if len(reservas.columns) == 6:
            reservas.columns = COLUNAS_RESERVAS
        else:
            raise ValueError(
<<<<<<< HEAD
                "O relatorio_assentos.csv precisa ter as seis colunas: "
=======
                "O relatorio_assentos.csv precisa ter as colunas: "
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
                + ", ".join(COLUNAS_RESERVAS)
            )

    for coluna in COLUNAS_RESERVAS:
        reservas[coluna] = reservas[coluna].astype(str).str.strip()

    reservas = reservas[
<<<<<<< HEAD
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

=======
        reservas["assento"].str.fullmatch(r"[A-F][1-8]", na=False)
    ]

    return reservas.drop_duplicates(
        subset=["filme", "sala", "dia", "horario", "assento"],
        keep="first"
    )


def salvar_receita(dados):
    receita_atual = carregar_csv(ARQ_RECEITA, COLUNAS_RECEITA)

    if list(receita_atual.columns) != COLUNAS_RECEITA:
        receita_atual = pd.DataFrame(columns=COLUNAS_RECEITA)

    nova_compra = pd.DataFrame(
        [dados],
        columns=COLUNAS_RECEITA
    )

    receita_final = pd.concat(
        [receita_atual, nova_compra],
        ignore_index=True
    )

    receita_final.to_csv(
        ARQ_RECEITA,
        index=False,
        encoding="utf-8-sig"
    )


def criar_id_compra(dados):
    identificador = (
        f'{dados["cliente"]}|{dados["filme"]}|'
        f'{dados["sala"]}|{dados["dia"]}|'
        f'{dados["horario"]}|{dados["assentos"]}'
    )

    return hashlib.sha256(
        identificador.encode("utf-8")
    ).hexdigest()[:16]


# =========================================================
# VERIFICAR E CARREGAR ARQUIVOS
# =========================================================

for arquivo, nome in [
    (ARQ_FILMES, "filme.csv"),
    (ARQ_SESSOES, "sessao.csv")
]:
    if not arquivo.exists():
        st.error(f"O arquivo Dados/{nome} não foi encontrado.")
        st.stop()

try:
    filmes_df = carregar_csv(ARQ_FILMES)
    sessoes_df = carregar_csv(ARQ_SESSOES)
    reservas_df = carregar_reservas()

except Exception as erro:
    st.error(f"Erro ao carregar os arquivos: {erro}")
    st.stop()

if not {"Nome", "Valor"}.issubset(filmes_df.columns):
    st.error(
        "O arquivo filme.csv precisa possuir as colunas 'Nome' e 'Valor'."
    )
    st.stop()

colunas_sessao = ["filme", "sala", "sessao", "sessao2", "dia"]

if not all(coluna in sessoes_df.columns for coluna in colunas_sessao):
    st.error("Verifique as colunas do arquivo sessao.csv.")
    st.stop()

filmes_df["Nome"] = filmes_df["Nome"].astype(str).str.strip()

filmes_df["Valor"] = pd.to_numeric(
    filmes_df["Valor"].astype(str).str.replace(",", ".", regex=False),
    errors="coerce"
)

for coluna in colunas_sessao:
    sessoes_df[coluna] = sessoes_df[coluna].astype(str).str.strip()

# =========================================================
# TELA DE PAGAMENTO
# =========================================================

if st.session_state["etapa_cadastro"] == "pagamento":

    dados = st.session_state["dados_pagamento"]

    st.title("💳 Pagamento do Ingresso")
    st.caption("Confira os dados da reserva antes de finalizar.")
    st.divider()

    st.subheader("Dados do cliente")

    col1, col2 = st.columns(2)

    with col1:
        st.write(f'**Cliente:** {dados["cliente"]}')
        st.write(f'**Filme:** {dados["filme"]}')
        st.write(f'**Sala:** {dados["sala"]}')

    with col2:
        st.write(f'**Dia:** {dados["dia"]}')
        st.write(f'**Horário:** {dados["horario"]}')
        st.write(f'**Assentos:** {dados["assentos"]}')

    st.divider()

    st.subheader("Resumo do pagamento")

    col3, col4, col5 = st.columns(3)

    with col3:
        st.metric("Quantidade de ingressos", dados["quantidade"])

    with col4:
        st.metric(
            "Valor por ingresso",
            f'R$ {dados["valor_unitario"]:.2f}'.replace(".", ",")
        )

    with col5:
        st.metric(
            "Valor total",
            f'R$ {dados["valor_total"]:.2f}'.replace(".", ",")
        )

    st.divider()

    st.subheader("Forma de pagamento")

    forma_pagamento = st.radio(
        "Selecione a forma de pagamento:",
        [
            "Pix",
            "Cartão de crédito",
            "Cartão de débito",
            "Dinheiro"
        ],
        horizontal=True,
        key="forma_pagamento_v4"
    )

    st.info(
        "Pagamento simulado para o projeto. "
        "Nenhuma cobrança bancária real será realizada."
    )

    st.divider()

    col_voltar, col_finalizar = st.columns(2)

    with col_voltar:
        if st.button(
            "← Voltar ao cadastro",
            use_container_width=True
        ):
            st.session_state["etapa_cadastro"] = "cadastro"
            st.rerun()

    with col_finalizar:
        if st.button(
            "✅ Realizar reserva",
            type="primary",
            use_container_width=True
        ):

            try:
                # Verificar novamente se os assentos continuam livres
                reservas_atualizadas = carregar_reservas()

                reservas_sessao = reservas_atualizadas[
                    (reservas_atualizadas["filme"] == dados["filme"])
                    & (reservas_atualizadas["sala"] == dados["sala"])
                    & (reservas_atualizadas["dia"] == dados["dia"])
                    & (reservas_atualizadas["horario"] == dados["horario"])
                ]

                ocupados_agora = set(
                    reservas_sessao["assento"].tolist()
                )

                assentos_escolhidos = set(dados["lista_assentos"])

                conflitos = sorted(
                    assentos_escolhidos & ocupados_agora
                )

                if conflitos:
                    st.error(
                        "Não foi possível concluir. "
                        "Estes assentos já foram reservados: "
                        + ", ".join(conflitos)
                    )

                    st.session_state["etapa_cadastro"] = "cadastro"
                    st.session_state["cadastro_assentos_v4"] = []
                    st.rerun()

                else:
                    # Verificar se a compra já foi registrada
                    receita_atual = carregar_csv(
                        ARQ_RECEITA,
                        COLUNAS_RECEITA
                    )

                    if (
                        not receita_atual.empty
                        and "id_compra" in receita_atual.columns
                        and dados["id_compra"]
                        in receita_atual["id_compra"].astype(str).tolist()
                    ):
                        st.warning("Esta compra já foi registrada.")

                    else:
                        # Preparar os assentos para salvar
                        novas_reservas = pd.DataFrame(
                            [
                                {
                                    "cliente": dados["cliente"],
                                    "filme": dados["filme"],
                                    "sala": dados["sala"],
                                    "dia": dados["dia"],
                                    "horario": dados["horario"],
                                    "assento": assento
                                }
                                for assento in dados["lista_assentos"]
                            ],
                            columns=COLUNAS_RESERVAS
                        )

                        reservas_final = pd.concat(
                            [reservas_atualizadas, novas_reservas],
                            ignore_index=True
                        )

                        # Registrar os assentos ocupados
                        reservas_final.to_csv(
                            ARQ_RELATORIO,
                            index=False,
                            encoding="utf-8-sig"
                        )

                        # Registrar a receita da compra
                        compra = {
                            "id_compra": dados["id_compra"],
                            "cliente": dados["cliente"],
                            "filme": dados["filme"],
                            "sala": dados["sala"],
                            "dia": dados["dia"],
                            "horario": dados["horario"],
                            "assentos": dados["assentos"],
                            "quantidade": dados["quantidade"],
                            "valor_unitario": f'{dados["valor_unitario"]:.2f}',
                            "valor_total": f'{dados["valor_total"]:.2f}',
                            "forma_pagamento": forma_pagamento,
                            "status": "Compra confirmada",
                            "data_compra": datetime.now().strftime(
                                "%d/%m/%Y %H:%M:%S"
                            )
                        }

                        salvar_receita(compra)

                        st.session_state["etapa_cadastro"] = "concluido"
                        st.session_state["comprovante_v4"] = compra
                        st.rerun()

            except Exception as erro:
                st.error(f"Erro ao finalizar a reserva: {erro}")

    st.stop()

# =========================================================
# TELA DE COMPRA CONCLUÍDA
# =========================================================

if st.session_state["etapa_cadastro"] == "concluido":

    comprovante = st.session_state["comprovante_v4"]

    st.title("🎉 Reserva realizada com sucesso!")
    st.success("Pagamento registrado e assentos reservados.")

    st.subheader("Comprovante")

    st.write(f'**Cliente:** {comprovante["cliente"]}')
    st.write(f'**Filme:** {comprovante["filme"]}')
    st.write(f'**Sala:** {comprovante["sala"]}')
    st.write(f'**Dia:** {comprovante["dia"]}')
    st.write(f'**Horário:** {comprovante["horario"]}')
    st.write(f'**Assentos:** {comprovante["assentos"]}')
    st.write(f'**Forma de pagamento:** {comprovante["forma_pagamento"]}')
    st.write(
        f'**Valor total:** R$ {float(comprovante["valor_total"]):.2f}'
        .replace(".", ",")
    )
    st.write(f'**Status:** {comprovante["status"]}')

    st.divider()

    if st.button("Realizar novo cadastro", use_container_width=True):
        st.session_state["etapa_cadastro"] = "cadastro"
        st.session_state["cadastro_assentos_v4"] = []
        st.session_state["cadastro_sessao_v4"] = ""
        st.session_state["dados_pagamento"] = None
        st.rerun()

    st.stop()

# =========================================================
# TELA DE CADASTRO E ESCOLHA DE ASSENTOS
# =========================================================

st.title("Cadastro de Clientes")
st.caption("Selecione uma sessão e escolha os assentos disponíveis.")
st.divider()

>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
st.subheader("1. Dados do cliente")

nome_cliente = st.text_input(
    "Nome do cliente",
    placeholder="Digite o nome completo",
    key="cadastro_nome_v4"
)

<<<<<<< HEAD

=======
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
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

<<<<<<< HEAD

=======
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
col_filme, col_sala, col_dia, col_horario = st.columns(
    [2.2, 0.8, 1.2, 1]
)

with col_filme:
    filme = st.selectbox(
        "Filme",
        lista_filmes,
        key="cadastro_filme_v4"
    )

<<<<<<< HEAD
dados_filme = sessoes_df[
    sessoes_df["filme"] == filme
]
=======
dados_filme = sessoes_df[sessoes_df["filme"] == filme]
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)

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

<<<<<<< HEAD
dados_sala = dados_filme[
    dados_filme["sala"] == sala
]
=======
dados_sala = dados_filme[dados_filme["sala"] == sala]
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)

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

<<<<<<< HEAD
dados_dia = dados_sala[
    dados_sala["dia"] == dia
]
=======
dados_dia = dados_sala[dados_sala["dia"] == dia]
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)

horarios = []

for _, linha in dados_dia.iterrows():
<<<<<<< HEAD

    for coluna in ["sessao", "sessao2"]:

=======
    for coluna in ["sessao", "sessao2"]:
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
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

<<<<<<< HEAD

=======
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
# =========================================================
# IDENTIFICAR A SESSÃO
# =========================================================

sessao_atual = f"{filme}|{sala}|{dia}|{horario}"

<<<<<<< HEAD
if st.session_state.get("cadastro_sessao_v4") != sessao_atual:

    st.session_state["cadastro_sessao_v4"] = sessao_atual
    st.session_state["cadastro_assentos_v4"] = []

if "cadastro_assentos_v4" not in st.session_state:
    st.session_state["cadastro_assentos_v4"] = []


# Consultar os assentos ocupados
=======
if st.session_state["cadastro_sessao_v4"] != sessao_atual:
    st.session_state["cadastro_sessao_v4"] = sessao_atual
    st.session_state["cadastro_assentos_v4"] = []

# Consultar assentos ocupados
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
reservas_sessao = reservas_df[
    (reservas_df["filme"] == filme)
    & (reservas_df["sala"] == sala)
    & (reservas_df["dia"] == dia)
    & (reservas_df["horario"] == horario)
]

ocupados = set(reservas_sessao["assento"].tolist())

<<<<<<< HEAD
# Remover assentos que já estejam ocupados
=======
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
selecionados = [
    assento
    for assento in st.session_state["cadastro_assentos_v4"]
    if assento not in ocupados
]

st.session_state["cadastro_assentos_v4"] = selecionados

<<<<<<< HEAD

=======
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
# =========================================================
# MAPA DE ASSENTOS
# =========================================================

st.divider()
st.subheader("2. Escolha seus assentos")

<<<<<<< HEAD
# Tela do cinema
=======
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
col_tela_esq, col_tela_centro, col_tela_dir = st.columns([1, 3, 1])

with col_tela_centro:
    with st.container(border=True):
        st.markdown("**TELA DO CINEMA**")

<<<<<<< HEAD

# Seis fileiras com oito assentos
=======
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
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

<<<<<<< HEAD

# =========================================================
# RESUMO DOS ASSENTOS
=======
# =========================================================
# RESUMO DA RESERVA
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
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

<<<<<<< HEAD

=======
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
with col_quantidade:

    st.metric("Selecionados", len(selecionados))
    st.metric("Ocupados", len(ocupados))
    st.metric("Disponíveis", 48 - len(ocupados))

<<<<<<< HEAD

# =========================================================
# CONFIRMAR RESERVA
=======
# =========================================================
# REALIZAR PAGAMENTO
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
# =========================================================

st.divider()

if st.button(
<<<<<<< HEAD
    "Confirmar reserva",
=======
    "💳 Realizar pagamento",
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
    type="primary",
    use_container_width=True
):

    if not nome_cliente.strip():
<<<<<<< HEAD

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
=======
        st.warning("Digite o nome do cliente.")

    elif not selecionados:
        st.warning("Selecione pelo menos um assento.")

    else:
        # Buscar o preço diretamente em filme.csv
        dados_preco = filmes_df[
            filmes_df["Nome"] == filme
        ]

        if dados_preco.empty:
            st.error("Não foi possível encontrar o filme em filme.csv.")

        else:
            valor_unitario = dados_preco.iloc[0]["Valor"]

            if pd.isna(valor_unitario):
                st.error("O valor do filme não está preenchido corretamente.")

            else:
                lista_assentos = sorted(selecionados)
                assentos_texto = ", ".join(lista_assentos)

                quantidade = len(lista_assentos)
                valor_total = float(valor_unitario) * quantidade

                dados = {
                    "cliente": nome_cliente.strip(),
                    "filme": filme,
                    "sala": sala,
                    "dia": dia,
                    "horario": horario,
                    "lista_assentos": lista_assentos,
                    "assentos": assentos_texto,
                    "quantidade": quantidade,
                    "valor_unitario": float(valor_unitario),
                    "valor_total": valor_total
                }

                dados["id_compra"] = criar_id_compra(dados)

                st.session_state["dados_pagamento"] = dados
                st.session_state["etapa_cadastro"] = "pagamento"

                st.rerun()
>>>>>>> 8a456cd (feat: Seleção inicial 1.3.0)
