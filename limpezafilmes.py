import pandas as pd
import numpy as np

data = {
    'ID_Filme': [101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 101, 111, 112, 113],
    'Titulo': ['O Poderoso Chefão', 'Pulp Fiction: Tempo de Violência', 'Forrest Gump: O Contador de Histórias', 'A Origem', 'Matrix', 'Interestelar', 'Clube da Luta', 'A Vida é Bela', np.nan, 'O Senhor dos Anéis: A Sociedade do Anel', 'O Poderoso Chefão', 'Cidade de Deus', 'Parasita', 'Blade Runner 2049'],
    'Ano_Lancamento': [1972, 1994, 2500, 2010, np.nan, 2014, 1999, -1997, 2001, 2001, 1972, 2002, 2019, 2017],
    'Genero': ['Drama', 'Crime', 'Drama', 'Ficção Científica', 'FICCAO', 'FICÇÃO CIENTÍFICA', 'Drama', 'Guerra', 'Drama', 'Fantasia', 'Drama', 'CRIME', 'Comédia', 'Ficção Científica'],
    'Diretor': ['Francis Ford Coppola', 'Quentin Tarantino ', 'Robert Zemeckis', 'Christopher Nolan', 'Lana Wachowski', 'Christopher Nolan', 'David Fincher', 'Roberto Benigni', 'Peter Jackson', 'Peter Jackson ', 'Francis Ford Coppola', 'Fernando Meirelles', 'Bong Joon-ho', 'Denis Villeneuve'],
    'Avaliacao_IMDb': [9.2, 8.9, 8.8, 8.8, np.nan, 8.6, 8.8, 8.6, 8.5, 8.8, 9.2, 8.6, 8.6, 8.0],
    'Status_Producao': ['Finalizado', 'Finalizado', 'Finalizado', 'Finalizado', 'Em Lançamento', 'Finalizado', 'Finalizado', 'Finalizado', 'Finalizado', 'Finalizado', 'Finalizado', 'Finalizado', 'Finalizado', 'Finalizado']
}

pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)
df_filmes = pd.DataFrame(data)
print(df_filmes)
print(df_filmes['Titulo'])

print (df_filmes)
print ("\n Informações iniciais do DataFrame:")
print(df_filmes.info())
print("\n Valores nulos iniciais:")
print(df_filmes.isnull().sum())
print("\n Registros duplicados iniciais:")
print (df_filmes.duplicated().sum())

# Início da Limpeza: Eliminar dados vazios de Título e Ano
df_limpo = df_filmes.dropna(subset= ['Titulo', 'Ano_Lancamento']).copy()
print()
print (df_limpo['Titulo'],[df_limpo['Ano_Lancamento']])

#Preencher dados vazios não essenciais
mediana_avaliacao = df_limpo['Avaliacao_IMDb'].median()
print(f"Mediana de 'Avaliação do IMDb' para preencher os nulos: {mediana_avaliacao}")
df_limpo['Avaliacao_IMDb'] = df_limpo['Avaliacao_IMDb'].fillna(mediana_avaliacao)
print(df_limpo)

#Padronização de Formatos e Remoção de Espaços
for col in ['Genero']:
    if df_limpo[col].dtype == "object":
        #Correção não usar inplace=True, retribuir o resultado
        df_limpo[col] = df_limpo[col].str.strip().str.lower()
print("Colunas de texto padronizadas (minúsuclas e sem espaços extras).")
print(df_limpo)

#Substituição de Valores inconsistentes

print ("Tratando anos de lançamento impossíveis (1800 < Ano_Lancamento > 2025)")
df_limpo['Ano_Lancamento'] = df_limpo['Ano_Lancamento'].astype(float)
df_limpo.loc[(df_limpo['Ano_Lancamento'] < 1800) | (df_limpo['Ano_Lancamento'] > 2025), 'Ano_Lancamento'] = np.nan
df_limpo = df_limpo.dropna(subset= ['Ano_Lancamento']).copy()
df_limpo['Ano_Lancamento'] = df_limpo['Ano_Lancamento'].astype(int)
print("\n DF limpo")
print(df_limpo)

#Eliminando repetições

df_limpo = df_limpo.drop_duplicates()

#Finalização

print("\n--- 3. Dados Limpos (Resultado)")
print(df_limpo)
print("\nInformações finais do Dataframe:")
df_limpo.info()
print("\n Valores nulos finais:")
print(df_limpo.isnull().sum())
print("\n Registros duplicados finais:")
print (df_limpo.duplicated().sum())
