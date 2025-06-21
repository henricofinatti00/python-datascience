import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import sqlite3 # Importamos o módulo sqlite3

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

# --- FUNÇÃO PARA SALVAR NO SQLITE ---
def save_to_sqlite(df: pd.DataFrame, db_file: str, table_name: str, columns_to_save: list = None):
    """
    Salva um DataFrame (ou um subconjunto de colunas dele) em uma tabela de um banco de dados SQLite.

    Args:
        df (pd.DataFrame): O DataFrame a ser salvo.
        db_file (str): O nome do arquivo do banco de dados SQLite (ex: 'meu_banco.db').
        table_name (str): O nome da tabela onde os dados serão armazenados.
        columns_to_save (list, opcional): Uma lista de nomes de colunas para salvar.
                                         Se None, todas as colunas serão salvas.
    """
    if df.empty:
        st.warning("DataFrame vazio. Nada para salvar no SQLite.")
        return

    # Se colunas_para_salvar for especificado, cria um novo DataFrame apenas com essas colunas
    df_to_save = df
    if columns_to_save:
        # Filtra apenas as colunas que existem no DataFrame original
        existing_columns = [col for col in columns_to_save if col in df.columns]
        if not existing_columns:
            st.warning("Nenhuma das colunas selecionadas foi encontrada no DataFrame. Salvando DataFrame vazio no SQLite.")
            df_to_save = pd.DataFrame()
        else:
            df_to_save = df[existing_columns]
            if len(existing_columns) < len(columns_to_save):
                st.warning(f"Algumas colunas selecionadas não foram encontradas no DataFrame e foram ignoradas: "
                           f"{list(set(columns_to_save) - set(existing_columns))}")

    if df_to_save.empty:
        st.warning("DataFrame para salvar no SQLite está vazio após seleção de colunas. Nada para salvar.")
        return


    conn = None # Inicializa conn para garantir que esteja definido
    try:
        conn = sqlite3.connect(db_file)
        st.info(f"Conectando ao banco de dados SQLite: '{db_file}'...")
        # Usa if_exists='replace' para sempre sobrescrever a tabela com os dados mais recentes
        # Se você quiser adicionar dados, use 'append'.
        df_to_save.to_sql(table_name, conn, if_exists='replace', index=False)
        st.success(f"Dados salvos com sucesso na tabela '{table_name}' no banco de dados '{db_file}'!")

    except sqlite3.Error as e:
        st.error(f"Erro ao salvar dados no SQLite: {e}")
    finally:
        if conn:
            conn.close()
            st.info("Conexão com o banco de dados SQLite fechada.")

# --- NOVA FUNÇÃO PARA CARREGAR DO SQLITE ---
def load_data_from_sqlite(db_file: str, table_name: str) -> pd.DataFrame:
    """
    Carrega dados de uma tabela de um banco de dados SQLite para um DataFrame.

    Args:
        db_file (str): O nome do arquivo do banco de dados SQLite.
        table_name (str): O nome da tabela de onde os dados serão carregados.

    Returns:
        pd.DataFrame: O DataFrame carregado do SQLite, ou um DataFrame vazio em caso de erro.
    """
    conn = None
    try:
        conn = sqlite3.connect(db_file)
        st.info(f"Tentando carregar dados da tabela '{table_name}' do banco de dados SQLite: '{db_file}'...")
        df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
        # Reconvertendo 'data_venda' e 'valor' pois o SQLite pode armazená-los como texto ou numérico genérico
        if 'data_venda' in df.columns:
            df['data_venda'] = pd.to_datetime(df['data_venda'], errors='coerce')
        if 'valor' in df.columns:
            df['valor'] = pd.to_numeric(df['valor'], errors='coerce').fillna(0)
        st.success(f"Dados carregados com sucesso do SQLite!")
        return df
    except sqlite3.OperationalError:
        st.warning(f"A tabela '{table_name}' ou o banco de dados '{db_file}' não existe ou está vazio.")
        return pd.DataFrame()
    except Exception as e:
        st.error(f"Erro ao carregar dados do SQLite: {e}")
        return pd.DataFrame()
    finally:
        if conn:
            conn.close()
            st.info("Conexão com o banco de dados SQLite fechada após carregamento.")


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


# --- CONFIGURAÇÃO E EXECUÇÃO DO DASHBOARD STREAMLIT ---
st.set_page_config(
    page_title="Dashboard de Análise de Vendas",
    page_icon="📊",
    layout="wide"  # Define o layout para ocupar a largura total da tela
)

st.title("📊 Dashboard Interativo de Análise de Vendas")
st.write(
    "Este dashboard permite analisar dados de vendas. Escolha a fonte dos dados abaixo.")
st.markdown("---")

# --- SELEÇÃO DA FONTE DE DADOS ---
data_source = st.radio(
    "Selecione a fonte dos dados:",
    ('Arquivos CSV (Janeiro e Fevereiro)', 'Banco de Dados SQLite'),
    key='data_source_selector'
)

df_processed = pd.DataFrame() # Inicializa df_processed como um DataFrame vazio

sqlite_db_file = 'dados_vendas_dashboard.db'
sqlite_table_name = 'vendas_combinadas'

if data_source == 'Arquivos CSV (Janeiro e Fevereiro)':
    st.header("Carregando Dados dos Arquivos CSV...")
    df_janeiro_raw = load_specific_sales_data('vendas_janeiro.csv')
    df_fevereiro_raw = load_specific_sales_data('vendas_fevereiro.csv')

    # Verificar se ambos os DataFrames foram carregados com sucesso antes de concatenar
    if not df_janeiro_raw.empty and not df_fevereiro_raw.empty:
        df_raw_combined = pd.concat([df_janeiro_raw, df_fevereiro_raw], ignore_index=True)
        st.success("Dados de Janeiro e Fevereiro combinados com sucesso!")
        st.subheader("Prévia dos Dados Brutos Combinados:")
        st.dataframe(df_raw_combined.head())

        # --- PRÉ-PROCESSAMENTO DOS DATAOS ---
        st.header("Processando Dados...")
        df_processed = preprocess_data(df_raw_combined.copy())  # Usar .copy() para evitar SettingWithCopyWarning
    else:
        st.error("Não foi possível carregar os dados de vendas de um ou ambos os arquivos CSV.")
        st.info("Certifique-se de que 'vendas_janeiro.csv' e 'vendas_fevereiro.csv' estão na mesma pasta do script.")

elif data_source == 'Banco de Dados SQLite':
    st.header("Carregando Dados do Banco de Dados SQLite...")
    df_processed = load_data_from_sqlite(sqlite_db_file, sqlite_table_name)
    if df_processed.empty:
        st.error(f"Não foi possível carregar dados do SQLite. Certifique-se de que o arquivo '{sqlite_db_file}' existe e contém a tabela '{sqlite_table_name}'.")
        st.info("Para gerar o arquivo SQLite, selecione 'Arquivos CSV' e execute o app uma vez.")

st.markdown("---")

if not df_processed.empty:
    # --- SELEÇÃO DE COLUNAS PARA SALVAR NO SQLITE ---
    st.header("Seleção de Colunas para Gravar no SQLite")
    all_columns = df_processed.columns.tolist()
    default_columns_to_save = ['data_venda', 'produto', 'valor'] # Colunas sugeridas por padrão

    # Filtra as colunas padrão que realmente existem no DataFrame
    preselected_columns = [col for col in default_columns_to_save if col in all_columns]
    if not preselected_columns and all_columns: # Se não há padrão e há colunas, selecione todas
        preselected_columns = all_columns

    selected_columns_to_save = st.multiselect(
        "Selecione as colunas do DataFrame processado para salvar no SQLite:",
        options=all_columns,
        default=preselected_columns,
        help="As colunas selecionadas serão gravadas no arquivo SQLite, substituindo dados anteriores da tabela."
    )

    # --- SALVAR NO SQLITE (sempre salva a versão processada, independentemente da fonte de carregamento) ---
    st.header("Salvando Dados Processados no SQLite (Atualização)")
    # Chama a função save_to_sqlite com as colunas selecionadas
    save_to_sqlite(df_processed, sqlite_db_file, sqlite_table_name, columns_to_save=selected_columns_to_save)
    st.markdown("---")

    st.subheader("Prévia dos Dados Processados (Fonte Atual):")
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
        "Este dashboard agora permite carregar dados de arquivos CSV ou de um banco de dados SQLite. Os dados processados são sempre salvos/atualizados no arquivo SQLite `dados_vendas_dashboard.db`, com a opção de selecionar as colunas a serem gravadas.")
else:
    st.error("Não foi possível carregar ou processar os dados para exibir o dashboard.")

# Rodapé simples
st.markdown("---")
st.markdown("Desenvolvido com Streamlit")