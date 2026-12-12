# Bibliotecas
import streamlit as st
import csv
from pathlib import Path
from datetime import datetime

# Arquivos e colunas
PASTA = Path(__file__).resolve().parents[1]
DADOS = PASTA / "Dados"
ARQ_FILMES = DADOS / "filme.csv"
ARQ_SESSOES = DADOS / "sessao.csv"
ARQ_RESERVAS = DADOS / "relatorio_assentos.csv"
ARQ_RECEITA = DADOS / "receita.csv"
COLUNAS_RESERVAS = ["cliente", "filme", "sala", "dia", "horario", "assento"]
COLUNAS_RECEITA = [
    "id_compra", "cliente", "filme", "sala", "dia", "horario", "assentos",
    "quantidade", "quantidade_inteira", "quantidade_meia", "valor_unitario",
    "valor_bilheteria", "valor_bomboniere_bruto", "desconto_bomboniere",
    "valor_bomboniere", "bomboniere", "valor_total", "forma_pagamento", "status", "data_compra"
]

# Preços da bomboniere (podem ser alterados conforme o cinema)
PRODUTOS = {"Pipoca": 15.00, "Refrigerante": 8.00, "Combo Família": 40.00}
CAPACIDADE = 48


# Funções
def carregar_csv(arquivo, colunas):
    if arquivo.exists() == False or arquivo.stat().st_size == 0:
        return []
    with open(arquivo, "r", encoding="utf-8-sig", newline="") as arquivo_csv:
        leitor = csv.DictReader(arquivo_csv)
        return list(leitor)


def carregar_reservas():
    DADOS.mkdir(exist_ok=True)
    if ARQ_RESERVAS.exists() == False:
        antigo = DADOS / "assentos_ocupados.csv"
        if antigo.exists() == True:
            reservas = carregar_csv(antigo, COLUNAS_RESERVAS)
        else:
            reservas = []
        salvar_csv(reservas, ARQ_RESERVAS, COLUNAS_RESERVAS)
    reservas = carregar_csv(ARQ_RESERVAS, COLUNAS_RESERVAS)
    chaves = set()
    reservas_sem_repeticao = []
    for reserva in reservas:
        if set(COLUNAS_RESERVAS).issubset(reserva.keys()) == False:
            raise ValueError("O relatório de assentos possui colunas inválidas.")
        chave = (reserva["filme"], reserva["sala"], reserva["dia"], reserva["horario"], reserva["assento"])
        if (chave in chaves) == False:
            chaves.add(chave)
            reservas_sem_repeticao.append(reserva)
    return reservas_sem_repeticao


def salvar_csv(linhas, arquivo, colunas):
    with open(arquivo, "w", encoding="utf-8-sig", newline="") as arquivo_csv:
        escritor = csv.DictWriter(arquivo_csv, fieldnames=colunas)
        escritor.writeheader()
        for linha in linhas:
            escritor.writerow({coluna: linha.get(coluna, "") for coluna in colunas})


def id_compra(dados):
    return datetime.now().strftime("%Y%m%d%H%M%S%f")


def reais(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def interface():
    st.set_page_config(page_title="Cadastro de Clientes", page_icon="👤", layout="wide")

    # Estado da página
    for chave, valor in {
        "etapa_cadastro": "cadastro", "cadastro_assentos_v4": [],
        "cadastro_sessao_v4": "", "dados_pagamento": None
    }.items():
        if (chave in st.session_state) == False:
            st.session_state[chave] = valor


    # Carregar arquivos
    try:
        filmes = carregar_csv(ARQ_FILMES, ["ID", "Nome", "Gênero", "Classificação", "Duração", "Sinopse", "Valor"])
        sessoes = carregar_csv(ARQ_SESSOES, ["filme", "sala", "sessao", "sessao2", "dia"])
        reservas = carregar_reservas()
    except Exception as erro:
        st.error(f"Erro ao carregar os dados: {erro}")
        st.stop()

    if (len(filmes) == 0 or set(["Nome", "Valor"]).issubset(filmes[0].keys()) == False
            or len(sessoes) == 0 or set(["filme", "sala", "sessao", "sessao2", "dia"]).issubset(sessoes[0].keys()) == False):
        st.error("Verifique as colunas dos arquivos filme.csv e sessao.csv.")
        st.stop()

    for filme_linha in filmes:
        filme_linha["Nome"] = (filme_linha["Nome"] or "").strip()
        try:
            filme_linha["Valor_numero"] = float((filme_linha["Valor"] or "").replace(",", "."))
        except ValueError:
            filme_linha["Valor_numero"] = None
    for sessao_linha in sessoes:
        for coluna in ["filme", "sala", "sessao", "sessao2", "dia"]:
            sessao_linha[coluna] = (sessao_linha[coluna] or "").strip()


    # Pagamento
    if st.session_state.etapa_cadastro == "pagamento":
        dados = st.session_state.dados_pagamento
        st.title("💳 Pagamento")
        st.caption("Confira os ingressos e os itens da bomboniere antes de finalizar.")
        st.write(f"**Cliente:** {dados['cliente']}  |  **Filme:** {dados['filme']}")
        st.write(f"**Sala:** {dados['sala']}  |  **Dia:** {dados['dia']}  |  **Horário:** {dados['horario']}")
        st.write(f"**Assentos:** {dados['assentos']}")

        a, b, c = st.columns(3)
        a.metric("Inteiras", dados["quantidade_inteira"])
        b.metric("Meias", dados["quantidade_meia"])
        c.metric("Ingressos", dados["quantidade"])
        st.write(f"**Bilheteria:** {reais(dados['valor_bilheteria'])}")
        st.write(f"**Bomboniere:** {reais(dados['valor_bomboniere_bruto'])}")
        if dados["desconto_bomboniere"] != 0:
            st.write(f"**Desconto combo família (10%):** -{reais(dados['desconto_bomboniere'])}")
        st.subheader(f"Total: {reais(dados['valor_total'])}")

        forma = st.radio("Forma de pagamento:", ["Pix", "Cartão de crédito", "Cartão de débito", "Dinheiro"], horizontal=True)
        st.info("Pagamento simulado para o projeto. Nenhuma cobrança real será realizada.")
        voltar, finalizar = st.columns(2)
        if voltar.button("← Voltar ao cadastro", use_container_width=True):
            st.session_state.etapa_cadastro = "cadastro"
            st.rerun()

        if finalizar.button("✅ Confirmar compra", type="primary", use_container_width=True):
            try:
                reservas = carregar_reservas()
                ocupados = set()
                for reserva in reservas:
                    if (reserva["filme"] == dados["filme"] and reserva["sala"] == dados["sala"]
                            and reserva["dia"] == dados["dia"] and reserva["horario"] == dados["horario"]):
                        ocupados.add(reserva["assento"])
                conflitos = ocupados.intersection(dados["lista_assentos"])

                if len(conflitos) != 0:
                    st.error("Estes assentos acabaram de ser reservados: " + ", ".join(sorted(conflitos)))
                    st.session_state.etapa_cadastro = "cadastro"
                    st.session_state.cadastro_assentos_v4 = []
                    st.rerun()

                if len(ocupados) + len(dados["lista_assentos"]) > CAPACIDADE:
                    st.error("Venda bloqueada: a capacidade máxima da sala foi atingida.")
                    st.stop()

                compra = {
                    **{c: dados[c] for c in ["cliente", "filme", "sala", "dia", "horario", "assentos", "quantidade"]},
                    "id_compra": dados["id_compra"],
                    "quantidade_inteira": dados["quantidade_inteira"],
                    "quantidade_meia": dados["quantidade_meia"],
                    "valor_unitario": f"{dados['valor_unitario']:.2f}",
                    "valor_bilheteria": f"{dados['valor_bilheteria']:.2f}",
                    "valor_bomboniere_bruto": f"{dados['valor_bomboniere_bruto']:.2f}",
                    "desconto_bomboniere": f"{dados['desconto_bomboniere']:.2f}",
                    "valor_bomboniere": f"{dados['valor_bomboniere']:.2f}",
                    "bomboniere": dados["bomboniere"],
                    "valor_total": f"{dados['valor_total']:.2f}",
                    "forma_pagamento": forma, "status": "Compra confirmada",
                    "data_compra": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
                }

                receita = carregar_csv(ARQ_RECEITA, COLUNAS_RECEITA)
                compra_ja_registrada = False
                for registro in receita:
                    if registro.get("id_compra", "") == dados["id_compra"]:
                        compra_ja_registrada = True
                        break
                if compra_ja_registrada == True:
                    st.warning("Esta compra já foi registrada.")
                    st.stop()

                novas = []
                for assento in dados["lista_assentos"]:
                    nova_reserva = {c: dados[c] for c in ["cliente", "filme", "sala", "dia", "horario"]}
                    nova_reserva["assento"] = assento
                    novas.append(nova_reserva)
                reservas.extend(novas)
                receita.append(compra)
                salvar_csv(reservas, ARQ_RESERVAS, COLUNAS_RESERVAS)
                salvar_csv(receita, ARQ_RECEITA, COLUNAS_RECEITA)
                st.session_state.comprovante_v4 = compra
                st.session_state.etapa_cadastro = "concluido"
                st.rerun()
            except Exception as erro:
                st.error(f"Erro ao finalizar a compra: {erro}")
        st.stop()


    # Compra concluída
    if st.session_state.etapa_cadastro == "concluido":
        compra = st.session_state.comprovante_v4
        st.title("🎉 Compra realizada com sucesso!")
        st.success("Pagamento registrado e assentos reservados.")
        for rotulo, chave in [
            ("Cliente", "cliente"), ("Filme", "filme"), ("Sala", "sala"), ("Dia", "dia"),
            ("Horário", "horario"), ("Assentos", "assentos"), ("Pagamento", "forma_pagamento"),
            ("Ingressos inteiros", "quantidade_inteira"), ("Meias-entradas", "quantidade_meia"),
            ("Bilheteria", "valor_bilheteria"), ("Bomboniere", "valor_bomboniere"),
            ("Desconto", "desconto_bomboniere"), ("Valor total", "valor_total"), ("Status", "status")
        ]:
            valor = compra.get(chave, "")
            if chave in ["valor_bilheteria", "valor_bomboniere", "desconto_bomboniere", "valor_total"]:
                valor = reais(float(valor or 0))
            st.write(f"**{rotulo}:** {valor}")
        if st.button("Realizar novo cadastro", use_container_width=True):
            for chave, valor in {
                "etapa_cadastro": "cadastro", "cadastro_assentos_v4": [],
                "cadastro_sessao_v4": "", "dados_pagamento": None
            }.items():
                st.session_state[chave] = valor
            st.rerun()
        st.stop()


    # Cadastro e escolha de assentos
    st.title("Cadastro de Clientes")
    st.caption("Selecione uma sessão, escolha os assentos e informe os ingressos e combos.")
    st.divider()
    nome = st.text_input("Nome do cliente", placeholder="Digite o nome completo", key="cadastro_nome_v4")

    filmes_disponiveis = []

    for filme_linha in filmes:
        nome_filme = filme_linha["Nome"]
        tem_sessao = False
        for sessao_linha in sessoes:
            if sessao_linha["filme"] == nome_filme:
                tem_sessao = True
                break
        if nome_filme != "" and tem_sessao == True and (nome_filme in filmes_disponiveis) == False:
            filmes_disponiveis.append(nome_filme)
    if len(filmes_disponiveis) == 0:
        st.warning("Nenhum filme possui sessões cadastradas.")
        st.stop()

    c1, c2, c3, c4 = st.columns([2.2, 0.8, 1.2, 1])
    with c1:
        filme = st.selectbox("Filme", filmes_disponiveis)
    dados_filme = []
    for linha in sessoes:
        if linha["filme"] == filme:
            dados_filme.append(linha)
    salas = sorted(set(linha["sala"] for linha in dados_filme))
    with c2:
        sala = st.selectbox("Sala", salas)
    dados_sala = []
    for linha in dados_filme:
        if linha["sala"] == sala:
            dados_sala.append(linha)
    dias = sorted(set(linha["dia"] for linha in dados_sala))
    with c3:
        dia = st.selectbox("Dia", dias)
    dados_dia = []
    for linha in dados_sala:
        if linha["dia"] == dia:
            dados_dia.append(linha)
    horarios = []

    for linha in dados_dia:
        if linha["sessao"] != "":
            horarios.append(linha["sessao"])
        if linha["sessao2"] != "":
            horarios.append(linha["sessao2"])

    horarios = sorted(set(horarios))
    if len(horarios) == 0:
        st.warning("Não existem horários cadastrados para esta sessão.")
        st.stop()
    with c4:
        horario = st.selectbox("Horário", horarios)

    sessao_atual = f"{filme}|{sala}|{dia}|{horario}"
    if st.session_state.cadastro_sessao_v4 != sessao_atual:
        st.session_state.cadastro_sessao_v4 = sessao_atual
        st.session_state.cadastro_assentos_v4 = []

    ocupados = set()
    for reserva in reservas:
        if (reserva["filme"] == filme and reserva["sala"] == sala
                and reserva["dia"] == dia and reserva["horario"] == horario):
            ocupados.add(reserva["assento"])
    selecionados = []
    for assento in st.session_state.cadastro_assentos_v4:
        if (assento in ocupados) == False:
            selecionados.append(assento)
    st.session_state.cadastro_assentos_v4 = selecionados
    disponiveis = CAPACIDADE - len(ocupados)

    st.divider()
    st.subheader("1. Escolha seus assentos")
    st.write(f"**Disponíveis:** {disponiveis} de {CAPACIDADE}")
    tela = st.columns([1, 3, 1])
    with tela[1]:
        with st.container(border=True):
            st.markdown("**TELA DO CINEMA**")

    for fileira in "ABCDEF":
        colunas = st.columns(8, gap="small")
        for numero, coluna in enumerate(colunas, 1):
            assento = f"{fileira}{numero}"
            with coluna:
                ocupado = assento in ocupados
                marcado = assento in selecionados
                if st.button(
                    assento, key=f"assento_{sessao_atual}_{assento}",
                    disabled=ocupado or (not marcado and len(selecionados) >= disponiveis),
                    type="primary" if marcado else "secondary", use_container_width=True
                ):
                    if marcado == True:
                        selecionados.remove(assento)
                    else:
                        selecionados.append(assento)
                    st.session_state.cadastro_assentos_v4 = selecionados
                    st.rerun()

    st.caption("Assentos ocupados ficam bloqueados. Cada assento corresponde a um ingresso.")

    # Tipos de ingresso
    st.divider()
    st.subheader("2. Ingressos")
    filme_valor = None
    for filme_linha in filmes:
        if filme_linha["Nome"] == filme:
            filme_valor = filme_linha["Valor_numero"]
            break
    if filme_valor == None:
        st.error("O valor do ingresso não está preenchido corretamente.")
        st.stop()

    i1, i2 = st.columns(2)
    with i1:
        meias = st.number_input(
            "Meias-entradas",
            min_value=0,
            max_value=len(selecionados),
            value=0,
            step=1,
            help="Quantidade de meias-entradas (o restante dos assentos será inteira)."
        )
    with i2:
        inteiras = len(selecionados) - int(meias)
        st.metric("Ingressos inteiros", inteiras)
        st.metric("Valor da inteira", reais(float(filme_valor)))
    st.caption("A meia-entrada custa 50% do valor base. Você pode escolher quantas meias quiser (até o total de assentos). Os demais ingressos serão inteiros.")

    # Bomboniere
    st.divider()
    st.subheader("3. Bomboniere")
    st.caption("Preços de exemplo, editáveis no início do arquivo cadastro.py.")
    b1, b2, b3 = st.columns(3)
    with b1:
        qtd_pipoca = st.number_input(f"Pipoca — {reais(PRODUTOS['Pipoca'])}", min_value=0, value=0, step=1)
    with b2:
        qtd_refri = st.number_input(f"Refrigerante — {reais(PRODUTOS['Refrigerante'])}", min_value=0, value=0, step=1)
    with b3:
        qtd_familia = st.number_input(f"Combo Família — {reais(PRODUTOS['Combo Família'])}", min_value=0, value=0, step=1)

    bomboniere_bruto = (
        qtd_pipoca * PRODUTOS["Pipoca"] +
        qtd_refri * PRODUTOS["Refrigerante"] +
        qtd_familia * PRODUTOS["Combo Família"]
    )
    if qtd_familia > 0:
        desconto = bomboniere_bruto * 0.10
    else:
        desconto = 0

    bomboniere_total = bomboniere_bruto - desconto
    if qtd_familia > 0:
        st.success(f"Combo Família aplicado: 10% de desconto na bomboniere ({reais(desconto)}).")

    # Resumo
    st.divider()
    st.subheader("4. Resumo da compra")
    valor_inteiras = int(inteiras) * float(filme_valor)
    valor_meias = int(meias) * float(filme_valor) * 0.5
    bilheteria = valor_inteiras + valor_meias
    total = bilheteria + bomboniere_total
    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Bilheteria", reais(bilheteria))
    r2.metric("Bomboniere", reais(bomboniere_total))
    r3.metric("Desconto", reais(desconto))
    r4.metric("Total", reais(total))
    st.write(f"**Cliente:** {nome.strip() or 'Não informado'}")
    st.write(f"**Sessão:** {filme} | Sala {sala} | {dia} às {horario}")
    if len(selecionados) != 0:
        texto_assentos = ", ".join(sorted(selecionados))
    else:
        texto_assentos = "Nenhum selecionado"

    st.write("**Assentos:** " + texto_assentos)

    if st.button("💳 Ir para pagamento", type="primary", use_container_width=True):
        if nome.strip() == "":
            st.warning("Digite o nome do cliente.")
        elif len(selecionados) == 0:
            st.warning("Selecione pelo menos um assento.")
        elif int(inteiras + meias) != len(selecionados):
            st.error("ERRO: a quantidade de inteiras e meias deve corresponder exatamente aos assentos selecionados.")
        elif len(ocupados) + len(selecionados) > CAPACIDADE:
            st.error("Venda bloqueada: a quantidade ultrapassa a capacidade da sala.")
        else:
            assentos = sorted(selecionados)
            dados = {
                "cliente": nome.strip(), "filme": filme, "sala": sala, "dia": dia, "horario": horario,
                "lista_assentos": assentos, "assentos": ", ".join(assentos), "quantidade": len(assentos),
                "quantidade_inteira": int(inteiras), "quantidade_meia": int(meias),
                "valor_unitario": float(filme_valor), "valor_bilheteria": bilheteria,
                "valor_bomboniere_bruto": bomboniere_bruto, "desconto_bomboniere": desconto,
                "valor_bomboniere": bomboniere_total, "valor_total": total,
                "bomboniere": f"Pipoca:{int(qtd_pipoca)}; Refrigerante:{int(qtd_refri)}; Combo Família:{int(qtd_familia)}"
            }
            dados["id_compra"] = id_compra(dados)
            st.session_state.dados_pagamento = dados
            st.session_state.etapa_cadastro = "pagamento"
            st.rerun()


interface()
