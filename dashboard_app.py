import sqlite3

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import sqlite3


# Funções que poderiam vir dos seus módulos refatorados (para simplicidade, estão aqui)

# --- FUNÇÕES DE DADOS E PRÉ-PROCESSAMENTO ---
def load_specific_sales_data(filepath: str) -> pd.DataFrame:
    """
    Carrega dados de vendas de um arquivo CSV específico, usando ';' como separador.

    Args:
        filepath (str): O caminho para o arquivo CSV.

    Returns:
        pd.DataFrame: Um DataFrame contendo os dados de vendas, ou um DataFrame vazio em caso de erro.
    """
    try:
        # Importante: Usar sep=';' para arquivos com ponto e vírgula como separador
        df = pd.read_csv(filepath, sep=';')
        st.success(f"Arquivo '{filepath}' carregado com sucesso!")
        return df
    except FileNotFoundError:
        st.error(
            f"Erro: O arquivo '{filepath}' não foi encontrado. Certifique-se de que ele está na mesma pasta que o script.")
        return pd.DataFrame()
    except pd.errors.EmptyDataError:
        st.warning(f"Aviso: O arquivo '{filepath}' está vazio.")
        return pd.DataFrame()
    except Exception as e:
        st.error(f"Ocorreu um erro ao carregar o arquivo '{filepath}': {e}")
        return pd.DataFrame()


def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Realiza o pré-processamento básico em um DataFrame de vendas.
    As operações incluem: normalizar nomes de colunas, remover linhas com valores ausentes,
    e converter a coluna 'data_venda' e 'valor' para tipos adequados.

    Args:
        df (pd.DataFrame): O DataFrame de vendas a ser limpo.

    Returns:
        pd.DataFrame: O DataFrame de vendas pré-processado.
    """
    if df.empty:
        st.warning("DataFrame vazio para pré-processamento. Retornando DataFrame vazio.")
        return df

    # Normalizar nomes das colunas
    df.columns = df.columns.str.lower().str.replace(' ', '_')

    # Remover linhas com valores ausentes
    initial_rows = df.shape[0]
    df = df.dropna()
    if df.shape[0] < initial_rows:
        st.info(
            f"Foram removidas {initial_rows - df.shape[0]} linhas com valores ausentes durante o pré-processamento.")

    # Converter 'data_venda' para datetime
    if 'data_venda' in df.columns:
        df['data_venda'] = pd.to_datetime(df['data_venda'], errors='coerce')
        # Remove linhas onde a data não pôde ser convertida (NaN/NaT)
        rows_before_date_dropna = df.shape[0]
        df = df.dropna(subset=['data_venda'])
        if df.shape[0] < rows_before_date_dropna:
            st.info(f"Foram removidas {rows_before_date_dropna - df.shape[0]} linhas com datas inválidas.")
    else:
        st.warning("Coluna 'data_venda' não encontrada para conversão de data.")

    # Converter 'valor' para numérico
    if 'valor' in df.columns:
        df['valor'] = pd.to_numeric(df['valor'], errors='coerce').fillna(0)
    else:
        st.warning("Coluna 'valor' não encontrada para conversão numérica.")

    st.success("Dados pré-processados com sucesso!")
    return df


# --- FUNÇÕES DE PLOTAGEM ---
def plot_sales_over_time(df: pd.DataFrame) -> plt.Figure:
    """
    Gera um gráfico de linha do total de vendas ao longo do tempo.

    Args:
        df (pd.DataFrame): O DataFrame de vendas processado.

    Returns:
        plt.Figure: Objeto Figure do Matplotlib.
    """
    if df.empty or 'data_venda' not in df.columns or 'valor' not in df.columns:
        st.warning("Dados insuficientes para gerar o gráfico de vendas ao longo do tempo.")
        return plt.figure()  # Retorna uma figura vazia

    # Agrupar vendas por data para plotagem
    sales_by_date = df.groupby(df['data_venda'].dt.date)['valor'].sum().reset_index()
    sales_by_date['data_venda'] = pd.to_datetime(sales_by_date['data_venda'])  # Garante que é datetime para plotagem

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(sales_by_date['data_venda'], sales_by_date['valor'], marker='o', linestyle='-', color='blue')
    ax.set_title('Total de Vendas ao Longo do Tempo', fontsize=16)
    ax.set_xlabel('Data', fontsize=12)
    ax.set_ylabel('Total de Vendas (R$)', fontsize=12)
    ax.grid(True, linestyle='--', alpha=0.7)
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()  # Ajusta o layout para evitar sobreposição
    return fig


def plot_top_products(df: pd.DataFrame, top_n: int = 5) -> plt.Figure:
    """
    Gera um gráfico de barras dos N produtos mais vendidos.

    Args:
        df (pd.DataFrame): O DataFrame de vendas processado.
        top_n (int): O número de produtos principais a serem exibidos.

    Returns:
        plt.Figure: Objeto Figure do Matplotlib.
    """
    if df.empty or 'produto' not in df.columns or 'valor' not in df.columns:
        st.warning("Dados insuficientes para gerar o gráfico de produtos mais vendidos.")
        return plt.figure()

    # Agrupar vendas por produto e selecionar os N maiores
    product_sales = df.groupby('produto')['valor'].sum().nlargest(top_n).reset_index()

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(product_sales['produto'], product_sales['valor'], color='skyblue')
    ax.set_title(f'Top {top_n} Produtos Mais Vendidos', fontsize=16)
    ax.set_xlabel('Produto', fontsize=12)
    ax.set_ylabel('Total de Vendas (R$)', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()

    # Adicionar rótulos de valor nas barras
    for bar in bars:
        yval = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, yval + 10, round(yval, 2), ha='center',
                va='bottom')  # Ajuste +10 para posição

    return fig

def save_to_sqlite(df:pd.DataFrame, db_file: str, table_name: str):
    if df.empty:
        st.warning("DataFrame vazio. Nada para salvar no SQLite")
        return

    conn = None
    try:
        conn = sqlite3.connect(db_file)
        st.info(f"Conectando ao banco de dados SQLite: '{db_file}'...")
        df.to_sql(table_name, conn, if_exists='replace', index=False)
        st.success(f"Dados salvos com sucesso na tabela '{table_name}' no banco de dados '{db_file}' !")

        st.subheader("Prévia dos dados salvos no SQLite")
        df_from_db = pd.read_sql_query(f"select * from {table_name} LIMIT 5", conn)
        st.dataframe(df_from_db)
    except sqlite3.Error as e:
        st.error(f"Rerro ao salvar dados do SQLite: {e}")
    finally:
        if conn:
            conn.close()
            st.info("Conexão com o Banco de Dados SQLite fechada.")


# --- CONFIGURAÇÃO E EXECUÇÃO DO DASHBOARD STREAMLIT ---
st.set_page_config(
    page_title="Dashboard de Análise de Vendas",
    page_icon="📊",
    layout="wide"  # Define o layout para ocupar a largura total da tela
)

st.title("📊 Dashboard Interativo de Análise de Vendas")
st.write(
    "Este dashboard está carregando dados de vendas de **Janeiro e Fevereiro de 2023** diretamente dos arquivos CSV.")
st.markdown("---")

# --- CARREGAMENTO E COMBINAÇÃO DOS DADOS ---
st.header("Carregando Dados...")
df_janeiro_raw = load_specific_sales_data('vendas_janeiro.csv')
df_fevereiro_raw = load_specific_sales_data('vendas_fevereiro.csv')

# Verificar se ambos os DataFrames foram carregados com sucesso antes de concatenar
if not df_janeiro_raw.empty and not df_fevereiro_raw.empty:
    df_raw_combined = pd.concat([df_janeiro_raw, df_fevereiro_raw], ignore_index=True)
    st.success("Dados de Janeiro e Fevereiro combinados com sucesso!")
    st.subheader("Prévia dos Dados Brutos Combinados:")
    st.dataframe(df_raw_combined.head())

    # --- PRÉ-PROCESSAMENTO DOS DADOS ---
    st.header("Processando Dados...")
    df_processed = preprocess_data(df_raw_combined.copy())  # Usar .copy() para evitar SettingWithCopyWarning

    if not df_processed.empty:
        # --- Salvar no SQLite ---
        st.markdown("---")
        st.header("Salvar Dados Processados no SQLite")
        sqlite_db_file = 'dados_vendas_dashboard.db'
        sqlite_table_name = 'vendas_combinadas'
        save_to_sqlite(df_processed, sqlite_db_file, sqlite_table_name)
        st.markdown("---")


        st.subheader("Prévia dos Dados Processados:")
        st.dataframe(df_processed.head())
        st.dataframe(df_processed.tail())  # Mostrar também o final para ver fevereiro
        st.write(f"Total de linhas após processamento: {df_processed.shape[0]}")
        st.write(
            f"Intervalo de datas nos dados: {df_processed['data_venda'].min().strftime('%d/%m/%Y')} a {df_processed['data_venda'].max().strftime('%d/%m/%Y')}")

        # --- MÉTRICAS PRINCIPAIS ---
        st.header("Métricas Principais")
        col1, col2, col3 = st.columns(3)

        total_sales = df_processed['valor'].sum() if 'valor' in df_processed.columns else 0
        num_transactions = df_processed.shape[0]
        avg_transaction_value = total_sales / num_transactions if num_transactions > 0 else 0

        with col1:
            st.metric("Total de Vendas", f"R$ {total_sales:,.2f}")
        with col2:
            st.metric("Número de Transações", f"{num_transactions}")
        with col3:
            st.metric("Valor Médio por Transação", f"R$ {avg_transaction_value:,.2f}")

        st.markdown("---")

        # --- VISUALIZAÇÕES ---
        st.header("Visualizações")

        # Slider para escolher o número de top produtos
        top_n_products = st.slider("Selecione o número de produtos para o gráfico 'Top Produtos':", min_value=1,
                                   max_value=10, value=5)

        col_chart1, col_chart2 = st.columns(2)

        with col_chart1:
            st.pyplot(plot_sales_over_time(df_processed))

        with col_chart2:
            st.pyplot(plot_top_products(df_processed, top_n_products))

        st.markdown("---")
        st.info(
            "Este dashboard utiliza dados pré-carregados dos arquivos `vendas_janeiro.csv` e `vendas_fevereiro.csv`. Para um código mais robusto, considere modularizar as funções em arquivos `.py` distintos.")
    else:
        st.error("Não foi possível processar os dados combinados. Verifique a estrutura dos arquivos CSV.")
else:
    st.error("Não foi possível carregar os dados de vendas de um ou ambos os arquivos CSV.")

# Rodapé simples
st.markdown("---")
st.markdown("Desenvolvido com Streamlit")