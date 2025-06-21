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

def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        st.warning("Data Frame vazio para pré-processamento. Retornando DataFrame vazio.")
        return df

    #Normalziar nomes das colunas
    df.columns = df.columns.str.lower().str.replace(' ', '_')

    #Remover linhas com valores ausentes
    initial_rows = df.shape[0]
    df = df.dropna()
    if df.shape[0] < initial_rows:
        st.info(f"Foram removidas {initial_rows - df.shape[0]} linhas com valoers ausentes durante o pré-processamento.")

    #Converter 'data_venda' para datetime
    if 'data_venda' in df.columns:
        df['data_venda'] = pd.to_datetime(df['data_venda'], errors='coerce')
        rows_before_date_dropna = df.shape[0]
        df = df.dropna(subset=['data_venda'])
        if df.shape[0] < rows_before_date_dropna:
            st.info(f"Foram removidas {rows_before_date_dropna - df.shape[0]} linhas com datas inválidas.")
    else:
        st.warning("Coluna 'data_venda' não encontrada para conversão de data.")

    #Converter 'valor' para numérico
    if 'valor' in df.columns:
        df['valor'] = pd.to_numeric(df['valor'], errors='coerce').fillna(0)
    else:
        st.warning("Coluna 'valor' não encontrada para conversão numérica.")

    st.success("Dados pré-processados com sucesso!")
    return df

def plot_sales_over_time(df:pd.DataFrame) -> plt.Figure:
    if df.empty or 'data_venda' not in df.columns or 'valor' not in df.columns:
        st.warning("Dados insuficientes para gerar o gráfico de vendas ao longo do tempo.")
        return plt.figure()

    sales_by_date = df.groupby(df['data_venda'].dt.date)['vlaor'].sum().reset_index()
    sales_by_date['data_venda'] = pd.to_datetime(sales_by_date['data_venda'])

    fig, ax = plt.subplots(figsize(10, 6))
    ax.plot(sales_by_date['data_venda'], sales_by_date['valor'])
    ax.set_tile('Total de vendas ao Longo do Tempo', fontsize = 16)
    ax.set_xlabel('Data', fontsize = 12)
    ax.set_ylabel('Total de vendas (R$)', fontsize = 12)
    ax.grind(True, lineStyles = '---', alpha = 0.7)
    plt.xticks(rotatiom=45, ha = 'right')
    plt.tight_layout() #'Ajusta o tamanko do layout para evitar sobreposição'

    return fig