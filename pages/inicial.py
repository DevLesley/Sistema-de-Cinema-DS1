#Bibliotecas
import streamlit as st


#rerun
if "rerun" not in st.session_state:
    st.session_state.rerun = False
    
#Colunas
coluna = st.columns(1)
with coluna[0]:
    with st.container(border = True):
        st.image("Assets/CineX.png", width = 950)
#Titulo

st.title("Bem vindo à pagina inicial!")
#Cabeçalho
st.header("Sistema Cinema DS")

#Colunas
coluna_1, coluna_2 = st.columns(2)

with coluna_1:
    with st.container(border = True):
        botao1 = st.button("🎬 Filmes em Cartaz", use_container_width = True)
        st.write("Verifique os filmes em cartaz atualmente")
with coluna_2:
    with st.container(border = True):
        botao2 = st.button("👤 Cadastrar Cliente", use_container_width = True)
        st.write("Cadastro de Clientes para sessões")

coluna_3, coluna_4 = st.columns(2)

with coluna_3:
    with st.container(border = True):
        botao3 = st.button("📊 Relatório geral", use_container_width = True)
        st.write("Relátorio de Dados gerais")
with coluna_4:
    with st.container(border = True):
        botao4 = st.button("🎟️ Verificar sessões", use_container_width = True)
        st.write("Verifica a lotação e dados das sessões")
if botao1:
    st.switch_page("pages/filmescartaz.py")
if botao2:
    st.switch_page("pages/cadastro.py")
if botao3:
    st.switch_page("pages/relatoriogeral.py")
if botao4:
    st.switch_page("pages/sessoes.py")