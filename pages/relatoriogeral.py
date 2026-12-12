# Bibliotecas
import streamlit as st
import csv
from pathlib import Path

# Arquivos
PASTA = Path(__file__).resolve().parents[1]
DADOS = PASTA / "Dados"
ARQUIVOS = {nome: DADOS / f"{nome}.csv" for nome in ["filme", "sessao", "relatorio_assentos", "receita"]}
COLUNAS_RESERVAS = ["cliente", "filme", "sala", "dia", "horario", "assento"]
CAPACIDADE = 48

# Funções
def carregar(arquivo, colunas=None):
    if arquivo.exists() == False or arquivo.stat().st_size == 0:
        return []
    with open(arquivo, "r", encoding="utf-8-sig", newline="") as arquivo_csv:
        leitor = csv.DictReader(arquivo_csv)
        return list(leitor)


def reais(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def numero(valor):
    try:
        return float(str(valor).replace(",", "."))
    except (ValueError, TypeError):
        return 0.0


def valores_unicos(linhas, coluna):
    valores = set()
    for linha in linhas:
        valor = linha.get(coluna, "")
        if valor != "":
            valores.add(valor)
    return sorted(valores)


def interface():
    st.set_page_config(page_title="Relatório Geral", page_icon="📊", layout="wide")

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

    if len(filmes) == 0 or {"Nome", "Valor"}.issubset(filmes[0].keys()) == False:
        st.error("Verifique as colunas do arquivo filme.csv.")
        st.stop()
    if len(sessoes) == 0 or {"filme", "sala", "sessao", "sessao2", "dia"}.issubset(sessoes[0].keys()) == False:
        st.error("Verifique as colunas do arquivo sessao.csv.")
        st.stop()
    if len(reservas) != 0 and set(COLUNAS_RESERVAS).issubset(reservas[0].keys()) == False:
        st.error("Verifique as colunas do arquivo relatorio_assentos.csv.")
        st.stop()

    for linha in filmes:
        for coluna in ["Nome", "Gênero", "Classificação", "Duração", "Sinopse", "Valor"]:
            linha[coluna] = (linha.get(coluna, "") or "").strip()
    for linha in sessoes:
        for coluna in ["filme", "sala", "sessao", "sessao2", "dia"]:
            linha[coluna] = (linha.get(coluna, "") or "").strip()
    for linha in reservas:
        for coluna in COLUNAS_RESERVAS:
            linha[coluna] = (linha.get(coluna, "") or "").strip()

    # Garantir colunas das compras antigas
    colunas_receita = [
        "cliente", "filme", "sala", "dia", "horario", "assentos", "quantidade",
        "quantidade_inteira", "quantidade_meia", "valor_total", "valor_bilheteria",
        "valor_bomboniere", "valor_bomboniere_bruto", "desconto_bomboniere",
        "bomboniere", "forma_pagamento", "status", "data_compra"
    ]
    for linha in receita:
        for coluna in colunas_receita:
            if (coluna in linha) == False:
                linha[coluna] = ""
        linha["valor_total_num"] = numero(linha["valor_total"])
        linha["valor_bilheteria_num"] = numero(linha["valor_bilheteria"])
        linha["valor_bomboniere_num"] = numero(linha["valor_bomboniere"])
        # Compras antigas registravam o total apenas como valor_total.
        if linha["valor_bilheteria"].strip() == "":
            linha["valor_bilheteria_num"] = linha["valor_total_num"]
        linha["quantidade_num"] = numero(linha["quantidade"])
        linha["inteiras_num"] = numero(linha["quantidade_inteira"])
        linha["meias_num"] = numero(linha["quantidade_meia"])
        linha["desconto_num"] = numero(linha["desconto_bomboniere"])

    # Resumo geral + filtros mini no item 1
    st.divider()
    st.header("💰 1. Faturamento")
    with st.expander("🔎 Filtros do faturamento", expanded=False):
        f1, f2, f3 = st.columns(3)
        f4, f5 = st.columns(2)
        clientes = ["Todos"] + valores_unicos(receita, "cliente")
        lista_filmes = ["Todos"] + sorted(set(valores_unicos(receita, "filme")) | set(valores_unicos(filmes, "Nome")))
        dias = ["Todos"] + sorted(set(valores_unicos(receita, "dia")) | set(valores_unicos(sessoes, "dia")))
        salas = ["Todas"] + sorted(set(valores_unicos(receita, "sala")) | set(valores_unicos(sessoes, "sala")))
        pagamentos = ["Todos"] + valores_unicos(receita, "forma_pagamento")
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

    compras = []
    for compra in receita:
        if compra["status"].lower() != "compra confirmada":
            continue
        if "filtro_cliente" in locals() and filtro_cliente != "Todos" and compra["cliente"] != filtro_cliente:
            continue
        if "filtro_filme" in locals() and filtro_filme != "Todos" and compra["filme"] != filtro_filme:
            continue
        if "filtro_dia" in locals() and filtro_dia != "Todos" and compra["dia"] != filtro_dia:
            continue
        if "filtro_sala" in locals() and filtro_sala != "Todas" and compra["sala"] != filtro_sala:
            continue
        if "filtro_pagamento" in locals() and filtro_pagamento != "Todos" and compra["forma_pagamento"] != filtro_pagamento:
            continue
        compras.append(compra)

    bilheteria = sum(compra["valor_bilheteria_num"] for compra in compras)
    bomboniere = sum(compra["valor_bomboniere_num"] for compra in compras)
    total = sum(compra["valor_total_num"] for compra in compras)
    ingressos = int(sum(compra["quantidade_num"] for compra in compras))
    inteiras = int(sum(compra["inteiras_num"] for compra in compras))
    meias = int(sum(compra["meias_num"] for compra in compras))
    descontos = sum(compra["desconto_num"] for compra in compras)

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
    for linha in sessoes:
        if linha["sessao"] != "":
            sessoes_lista.append({"Filme": linha["filme"], "Sala": linha["sala"], "Dia": linha["dia"], "Horário": linha["sessao"]})
        if linha["sessao2"] != "":
            sessoes_lista.append({"Filme": linha["filme"], "Sala": linha["sala"], "Dia": linha["dia"], "Horário": linha["sessao2"]})

    ocupacao = []
    sessoes_vistas = set()
    for sessao in sessoes_lista:
        chave = (sessao["Filme"], sessao["Sala"], sessao["Dia"], sessao["Horário"])
        if (chave in sessoes_vistas) == False:
            sessoes_vistas.add(chave)
            quantidade = set()
            for reserva in reservas:
                if (reserva["filme"] == sessao["Filme"] and reserva["sala"] == sessao["Sala"]
                        and reserva["dia"] == sessao["Dia"] and reserva["horario"] == sessao["Horário"]):
                    quantidade.add(reserva["assento"])
            ocupacao.append({
                **sessao,
                "Ocupados": len(quantidade),
                "Disponíveis": max(CAPACIDADE - len(quantidade), 0),
                "Ocupação (%)": round(len(quantidade) / CAPACIDADE * 100, 1)
            })
    if len(ocupacao) != 0:
        st.dataframe(ocupacao, use_container_width=True, hide_index=True)
    else:
        st.info("Nenhuma sessão encontrada.")

    # Histórico de compras (sem os filtros do faturamento)
    st.divider()
    st.header("🧾 3. Histórico de compras")
    todas_compras = []
    for compra in receita:
        if compra["status"].lower() == "compra confirmada":
            todas_compras.append(compra)
    if len(todas_compras) == 0:
        st.info("Nenhuma compra confirmada.")
    else:
        historico = []
        for compra in todas_compras:
            historico.append({
                "Cliente": compra["cliente"], "Filme": compra["filme"], "Sala": compra["sala"],
                "Dia": compra["dia"], "Horário": compra["horario"], "Assentos": compra["assentos"],
                "Ingressos": compra["quantidade"], "Inteiras": compra["quantidade_inteira"],
                "Meias": compra["quantidade_meia"], "Itens da bomboniere": compra["bomboniere"],
                "Bilheteria": reais(compra["valor_bilheteria_num"]),
                "Bomboniere": reais(compra["valor_bomboniere_num"]),
                "Desconto": reais(compra["desconto_num"]), "Total": reais(compra["valor_total_num"]),
                "Pagamento": compra["forma_pagamento"], "Data": compra["data_compra"]
            })
        st.dataframe(historico, use_container_width=True, hide_index=True)

    st.divider()
    st.caption("Sistema de Cinema DS | Relatório calculado a partir dos arquivos da pasta Dados.")


interface()
