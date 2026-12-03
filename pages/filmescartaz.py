#Bibliotecas
import streamlit as st
import csv

#titulo
coluna = st.columns(1)
with coluna[0]:
    with st.container(border = True):
        st.image("Assets/CineX.png", width = 950)
st.title("Filmes em cartaz:")
with open("Dados/filme.csv", "r", encoding="utf-8-sig") as Filme:
    Leitura = csv.reader(Filme, delimiter = ",")
    next(Leitura)

    for linha in Leitura:
        st.subheader(f"Filme: **{linha[1]}**")
        st.text(f"Sinopse: {linha[5]}")
        st.text(f"ID: {linha[0]}")