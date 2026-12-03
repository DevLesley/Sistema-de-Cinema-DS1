#Bibliotecas:
import streamlit as st

#Sistema reinicialização
if "logado" not in st.session_state:
    st.session_state.logado = False

#cadastando página
position = "sidebar" if st.session_state.logado else "hidden"

pagina_inicial = st.Page("pages/inicial.py", title = "👋 Página inicial", default = True)
pagina_filmes = st.Page("pages/filmescartaz.py", title = "🎬 Filmes em Cartaz")
pagina_cadastro = st.Page("pages/cadastro.py", title = "👤 Cadastrar o Cliente")
pagina_relatorio = st.Page("pages/relatoriogeral.py", title = "📊 Relátorio Geral")
pagina_sessoes = st.Page("pages/sessoes.py", title = "🎟️ Sessões")

navegacao_inicial = st.navigation([
    pagina_inicial,
    pagina_filmes,
    pagina_cadastro,
    pagina_relatorio,
    pagina_sessoes
],
position = position )

def func_login(Logado):
#Titulo
    coluna = st.columns(1)
    with coluna[0]:
        with st.container(border = True):
            st.image("Assets/CineX.png", width = 950)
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
    if Tentativa == "DS" and TentativaSenha == "123" and st.session_state.logado == False:
        st.text("Sucesso carregando página....")
        st.session_state.logado = True
        st.rerun()

    elif Tentativa != "DS" or TentativaSenha != "123":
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
    
