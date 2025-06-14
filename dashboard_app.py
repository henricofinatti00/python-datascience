import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

def load_specific_sales_data(filepath: str) -> pd.DataFrame:
    try:
        df = pd.read_csv(filepath, sep = ';')
        st.success(f"Aquivo '{filepath}' carregado com sucesso!")
        return df
    except FileNotFoundError:
        st.error(f"Erro:o arquivo '{filepath}' não foi encontrado!")
    except pd.errors.EmptyDataError:
        st.warning(f"Aviso: O arquivo '{filepath} está vazio!")
    except Exception as e:
        st.error(f"Ocorreu um erro ao carregar o arquivo '{filepath}': {e}")
        return pd.DataFrame()