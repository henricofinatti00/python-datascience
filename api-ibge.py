import requests

# URL da API do IBGE
url = "https://servicodados.ibge.gov.br/api/v1/localidades/estados"
#print(url, type(url))
#Fazendo a requisição

resposta = requests.get(url)
print (resposta)

estados = resposta.json()
print(estados)

for estado in estados:
    nome = estado['nome']
    sigla = estado['sigla']
    nomeRegiao = estado ['regiao']['nome']
    print(f"{sigla} - {nome} - Região - {nomeRegiao}")

print ("\nFim do Programa")