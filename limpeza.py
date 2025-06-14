import pandas as pd
import numpy as np

# --- 1. Criação de dados sujos (Simulação)
print("--- 1. Criação de dados sujos (Simulação) ---")
data = {
'ID_Cliente': [101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 101, 111],
'Nome': ['João Silva', 'Maria Santos', 'Pedro Costa', 'Ana oliveira', 'Luiz Souza', 'Mariana Gomes', 'Carlos ferreira', 'Larissa MARTINS', np.nan, 'Fernando Lima', 'João Silva', 'Julia Dias'],
'Idade': [25, 30, 150, 40, np.nan, 22, 35, -5, 28, 50, 25, 33],
'Sexo': ['Masc', 'Femi', 'M', 'f', 'Outro', 'F', 'Masculino', 'Feminino', 'M', 'N/A', 'Masc', 'Femi'],
'Cidade': ['São Paulo', 'Rio de Janeiro ', 'belo horizonte', 'São Paulo', 'Curitiba', 'Porto Alegre', 'Sao Paulo', 'Brasília', 'Recife', 'Salvador ', 'São Paulo', 'Rio de Janeiro'],
'Valor_Compra': [120.50, 300.00, 50.00, 75.20, np.nan, 210.00, 99.90, 15.00, 400.00, 60.00, 120.50, 180.00],
'Status': ['Ativo', 'Ativo', 'Inativo', 'Ativo', 'Ativo', 'Ativo', 'Inativo', 'Ativo', 'Ativo', 'Inativo', 'Ativo', 'Ativo']
}

df = pd.DataFrame(data)
print (df)
print ("\n Informações iniciais do DataFrame:")
print(df.info())
print("\n Valores nulos iniciais:")
print(df.isnull().sum())
print("\n Registros duplicados iniciais:")
print (df.duplicated().sum())

# --- 2. Início da Limpeza
# --- 2.1. Tratamento dos valores Nulos
#Opção A: remover linhas com Nulos (para colunas críticas)
#Vamos remover linhas onde Nome ou Idade são nulos, pois são essenciais para o cliente
print("\n--- 2. Início da Limpeza ---")
print("\nRemovendo linhas com nulos em 'Nome' ou 'Idade'")
# Usamos .copy() para garantir que df_limpo seja um DataFrame independente
df_limpo = df.dropna(subset=['Nome','Idade']).copy()
print(f"Linhas após remoção de Nulos: {len(df_limpo)} eram {len(df)} em um total de {len(df) - len(df_limpo)}")
print(df_limpo)

# Opção B: Preencher nulos (para colunas não críticas ou numéricas)
#Vamos preencher 'Valor_Compra' com a mediana, para não distorcer outliers
mediana_valor_compra = df_limpo['Valor_Compra'].median()
print(f"Mediana de 'Valor_Compra' para preencher os nulos: {mediana_valor_compra:.2f}")
#Correção: não usar inplace=True; retribuir o resultado
df_limpo['Valor_Compra'] = df_limpo['Valor_Compra'].fillna(mediana_valor_compra)
print("\n Valores nulos após tratamento:")
print(df_limpo.isnull().sum())
print(df_limpo)

# --- 2.2 Padronização de Formatos e Remoção de Espaços ---
print("\n --- 2.2 Padronização de Formatos e Remoção de Espaços ---")
# Colunas de Texto: converter para minúsculas e remover espaços em branco extras
for col in ['Nome', 'Sexo', 'Cidade', 'Status']:
    if df_limpo[col].dtype == "object":
        #Correção não usar inplace=True, retribuir o resultado
        df_limpo[col] = df_limpo[col].str.strip().str.lower()
print("Colunas de texto padronizadas (minúsuclas e sem espaços extras).")
print(df_limpo)

# --- 2.3 Substituição de valores inconsistentes
print("\n --- 2.3 Substituição de valores Inconsistentes --- ")
# Idade: Tratar valores impossíveis (negativos ou muito altos)
print ("Tratando idades impossíveis (0 < Idade > 100)")
df_limpo['Idade'] = df_limpo['Idade'].astype(float)
df_limpo.loc[(df_limpo['Idade'] < 0) | (df_limpo['Idade'] > 100), 'Idade'] = np.nan
mediana_idade = df_limpo['Idade'].median()

#Correção: Não usar inplace = True, ou seja, atribuir o resultado

df_limpo['Idade'] = df_limpo['Idade'].fillna(mediana_idade)
df_limpo['Idade'] = df_limpo['Idade'].astype(int) # Convertendo ao original
print(f"Idades impossíveis substituidas pela mediana: {mediana_idade:.0f}")
print(df_limpo)

# Sexo: Padronizar valores
print("Padronizando valores da coluna 'Sexo': ...")
mapeamento_sexo = {
    'masc': 'Masculino',
    'm': 'Masculino',
    'masculino': 'Masculino',
    'femi': 'Feminino',
    'f': 'Feminino',
    'feminino': 'Feminino',
    'n/a': 'Indefinido',
    'outro': 'Indefinido'
}
# print (mapeamento_sexo['femi'])
# Correção: não usar inplace = True
df_limpo['Sexo'] = df_limpo['Sexo'].replace(mapeamento_sexo)
print("Valores únicos de 'Sexo' após padronização", df_limpo['Sexo'].unique())
print(df_limpo['Sexo'])

# Cidade: Padronizar grafias (Ex: "Sao Paulo" para "São Paulo")
print("Padronizando grafias da coluna 'Cidade'...")
# CORREÇÃO: Não usar inplace=True, reatribuir o resultado (replace por padrão retorna uma nova série)
df_limpo['Cidade'] = df_limpo['Cidade'].replace({
'são paulo': 'São Paulo',
'sao paulo': 'São Paulo',
'belo horizonte': 'Belo Horizonte',
'rio de janeiro': 'Rio de Janeiro',
'curitiba': 'Curitiba',
'porto alegre': 'Porto Alegre',
'brasília': 'Brasília',
'recife': 'Recife',
'salvador': 'Salvador'
})
print ("Valores únicos de 'Cidade' após padronização:", df_limpo['Cidade'].unique())
print(df_limpo)

# --- 2.4 Remoção de Duplicados ---
print("\n --- 2.4 Remoção de Duplicados ---")
print(f"Registros de duplicados antes da remoção: {df_limpo.duplicated().sum()}")
df_limpo = df_limpo.drop_duplicates()
print(f"Registros duplicados após remoção: {df_limpo.duplicated().sum()}")

# --- 3. Dados Limpos (Resultado) ---
print("\n--- 3. Dados Limpos (Resultado)")
print(df_limpo)
print("\nInformações finais do Dataframe:")
df_limpo.info()
print("\n Valores nulos finais:")
print(df_limpo.isnull().sum())
print("\n Registros duplicados finais:")
print (df_limpo.duplicated().sum())