#Bibliotecas
import streamlit as st

#rerun
if "rerun" not in st.session_state:
    st.session_state.rerun = False

#Cadastro page
pagina_filmes = st.Page("pages/filmescartaz.py")
navegacao_filmes = st.navigation([pagina_filmes])

pagina_cadastro = st.Page("pages/cadastro.py")
navegacao_cadastro = st.navigation([pagina_cadastro])

pagina_relatorio = st.Page("pages/relatoriogeral.py")
navegacao_relatorio = st.navigation([pagina_relatorio])

#Titulo
def func_load(Logado):
    st.title("Bem vindo à pagina inicial!")
#Cabeçalho
    st.header("Sistema Cinema DS")
#Campo de escolha:
    Opcao = st.selectbox(
        "Selecione a opção desejada:",
        [ 
        "Filmes disponíveis",
        "Cadastrar Convidado",
        "Relatório geral"
        ]
        )
    return Opcao
if st.session_state == False:
    Opcao = func_load(1)
#Botão:
Seguir = st.button("Confirma")

#Navegação
if Opcao == "Filmes disponíveis" and Seguir == True:
    st.session_state.rerun = True
    navegacao_filmes.run()
if Opcao == "Cadastrar Convidado" and Seguir == True:
    st.session_state.rerun = True
    navegacao_cadastro.run()
if Opcao == "Relatório geral" and Seguir == True:
    st.session_state.rerun = True
    navegacao_relatorio.run()
if Seguir == True and st.session_state.rerun == True:
