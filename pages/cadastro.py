#Biblioteca
import streamlit as st
import csv
#Titulo
st.title("Cadastrar Cliente:")

with open("Dados/filme.csv", "r", encoding="utf-8-sig") as Filme:
    Leitura = csv.reader(Filme, delimiter = ",")
    next(Leitura)

#Campos de texto:
NomeCliente = st.text_input("Digite o nome do cliente: ")
FilmeEscolhido = st.selectbox("Selecione o Filme:",
    [
        "Velozes e Curiosos",
        "O Senhor dos Pastéis",
        "Missão Impossível: Esqueci a Senha",
        "De Volta para o Sofá",
        "Jurassic Lanche",
        "A Hora do Recreio Final",
        "Procurando o Wi-Fi",
        "O Poderoso Chefão de Cozinha",
        "Harry Pote e a Pedra Sociológica",
        "Os Vingativos do Condomínio"
])
#Façam aqui o sistema de lógica visual, com base nos dados do sessão.csv