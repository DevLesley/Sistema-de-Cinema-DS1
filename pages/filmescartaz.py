#Bibliotecas
import streamlit as st
import csv

#titulo
st.title("Filmes em cartaz:")
with open("Dados/filme.csv", "r", encoding="utf-8-sig") as Filme:
    Leitura = csv.reader(Filme, delimiter = ",")
    next(Leitura)

    for linha in Leitura:
        st.subheader(f"Nome do filme: **{linha[1]}**")
        st.text(f"Sinopse: {linha[5]}")
        st.text(f"ID: {linha[0]}")