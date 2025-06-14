import streamlit as st

st.set_page_config(layout="wide")
st.title("Meu primeiro aplicativo Streamlit no Pycharm")
st.write("Olá, mundo do Streamlit!")

if "i" not in st.session_state:
    st.session_state.i = 1

numero = st.slider("Escolha um número:",0,100,50)
st.write(f"O número que você escolheu é {numero}")

if st.button('Clique em mim'):
    st.success(f"Você clicou no botão {st.session_state.i} vezes!")
    st.session_state.i += 1

if st.button('Reset'):
    st.success("Resetado")
    st.session_state.i = 1
#1
