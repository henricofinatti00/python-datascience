import pandas as pd
import numpy as np

def salvar_csv(df_limpo, notas_df):
    """
    Salva o DataFrame 'df' em um arquivo CSV com o nome 'nome_arquivo'.
    """
    df_limpo.to_csv(notas_df, index=False, encoding='utf-8-sig')
    print(f"Arquivo '{notas_df}' salvo com sucesso!")


dados = {
    'Aluno': [
        'Ana', 'Bruno', 'Carla', 'Daniel', 'Elisa', 'Fábio', 'Giovana', 'Hugo', 'Iara', 'João',
        'Karla', 'Leandro', 'Mariana', 'Neto', 'Olga', 'Paulo', 'Quésia', 'Rafael', 'Sofia', 'Tiago',
        'Ursula', 'Vitor', 'Wanda', 'Xavier', 'Yasmin', 'Yigor', None, 'Zeca', 'Carla', None
    ],
    'Matemática': [
        7.5, -2.0, 105.0, 9.0, 5.5, None, 8.5, 6.5, 4.0, 7.0,
        3.5, 110.0, 8.0, 7.5, 6.0, -1.5, 8.5, 9.0, 7.0, 6.5,
        5.0, 7.5, 8.0, 9.5, 105.0, 6.0, 7.0, -3.0, 9.0, 8.5
    ],
    'Português': [
        8.0, 7.0, 6.5, 8.5, 7.0, 6.0, 9.0, 7.5, 6.0, 7.0,
        8.5, None, 6.0, 8.0, None, 6.5, 7.5, 8.0, 7.0, 6.0,
        8.0, 7.5, 7.0, 6.5, 8.0, 7.0, 6.5, 7.5, 8.0, 7.0
    ],
    'História': [
        6.5, 7.5, 7.0, 8.0, 6.0, 7.0, 7.5, 6.5, 7.0, 6.0,
        7.5, 7.0, 6.5, 7.5, 6.0, None, 7.5, 6.0, 7.0, None,
        7.0, 6.5, 7.5, 7.0, 6.5, 7.0, 7.5, 6.0, 7.0, 6.5
    ],
    'Geografia': [
        7.0, 7.5, 6.0, 9.0, 5.0, 6.5, 8.0, 7.0, 6.5, 7.0,
        7.5, 8.0, None, 7.5, 7.0, 6.5, 7.0, 6.0, 7.5, 7.0,
        6.5, 7.0, 7.5, 6.0, 7.0, 6.5, 7.0, 6.0, 7.5, 7.0
    ],
    'Estado': [
        'SP', 'RJ', 'MG', 'SP', 'RJ', 'MG', 'SP', 'RJ', 'MG', 'SP',
        'RJ', 'MG', 'SP', 'RJ', 'MG', 'SP', 'RJ', 'MG', 'SP', 'RJ',
        'MG', 'SP', 'RJ', 'MG', 'SP', 'RJ', 'MG', 'SP', None, 'MG'
    ]
}

df = pd.DataFrame(dados)
print (df)
print ("\n Informações iniciais do DataFrame:")
print(df.info())
print("\n Valores nulos iniciais:")
print(df.isnull().sum())

# Início da Limpeza: Eliminar dados vazios de Aluno e Estado
print ("Início da Limpeza: Eliminar dados vazios de Aluno e Estado")
df_limpo = df.dropna(subset= ['Aluno', 'Estado']).copy()
print()
print (df_limpo)

#Lista Matérias
materias = ['Matemática', 'Português', 'História', 'Geografia']

#Preencher dados vazios não essenciais
print ("Preencher dados vazios não essenciais")
for materia in materias:
    mediana = df_limpo[materia].median()
    df_limpo[materia] = df_limpo[materia].fillna(mediana)

print()
print(df_limpo)

# Substituição de valores inconsistentes
print("Substituição de valores inconsistentes")

for materia in materias:
    # Substitui valores < 0 ou > 10 por NaN
    df_limpo.loc[(df_limpo[materia] < 0) | (df_limpo[materia] > 10), materia] = np.nan

    # Calcula a mediana da matéria (ignorando NaNs)
    mediana = df_limpo[materia].median()

    # Preenche os NaNs com a mediana
    df_limpo[materia] = df_limpo[materia].fillna(mediana)

    print(f"Notas inválidas em '{materia}' substituídas pela mediana: {mediana}")
print(df_limpo)

print("Dados Limpos (Resultado)")
print(df_limpo)
print("\nInformações finais do Dataframe:")
df_limpo.info()
print("\n Valores nulos finais:")
print(df_limpo.isnull().sum())

salvar_csv(df_limpo, 'notas_df.csv')