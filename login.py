#Bibliotecas:
import streamlit as st

#cadastando página
pagina_inicial = st.Page("pages/inicial.py")
navegacao_inicial = st.navigation([pagina_inicial])

#Sistema reinicialização
if "logado" not in st.session_state:
    st.session_state.logado = False

def func_login(Logado):
#Titulo
    st.title("Sistema Cinema DS")
#Cabeçalho
    st.header("Página de cadastro:")
#Input do Nome do usuário:
    Tentativa = st.text_input(str("Digite o **usuário**: "))
#Input da Senha de usuário:
    TentativaSenha = st.text_input(str("Digite a **senha** do usuário"))
#Botão de proseguir
    Seguir = st.button("Prosseguir")
    return Tentativa, TentativaSenha, Seguir

#Função de fazer login
def func_inicial(Chave):
    if Tentativa == "ADM" and TentativaSenha == "123" and st.session_state.logado == False:
        st.text("Sucesso carregando página....")
        st.session_state.logado = True
        st.rerun()

    elif Tentativa != "ADM" or TentativaSenha != "123":
        st.text("Erro, tente novamente.")

#Atribuição das variaveis.
if st.session_state.logado == False:
    Tentativa, TentativaSenha, Seguir = func_login(1)
    if Seguir:
        func_inicial(1)
    else:
        pass
else:
    navegacao_inicial.run()
    
