import requests
import pandas as pd

# Substitua pela sua chave da API
API_KEY = 'f711f50ec851a1ae96ec08133dd56f4c'
URL = 'https://api.themoviedb.org/3/movie/popular'

# Parâmetros da requisição
params = {
    'api_key': API_KEY,
    'language': 'pt-BR',  # você pode usar 'en-US' se preferir inglês
    'page': 1
}

# Requisição GET
response = requests.get(URL, params=params)
dados = response.json()

# Extração dos dados dos filmes

filmes = dados['results']


#for filme in filmes:
#    nome_filme = filme['title']
#   print (f"Nome do filme: {filme['title']} | Nome original: {filme['original_title']} | {filme['release_date']}")

# Criação do DataFrame
df = pd.DataFrame(filmes)

# Exportação para CSV
df.to_csv('filmes_populares.csv', index=False, encoding='utf-8')

print("Arquivo CSV gerado com sucesso!")