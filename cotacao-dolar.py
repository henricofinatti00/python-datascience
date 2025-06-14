import requests
from bs4 import BeautifulSoup

url = "https://dolarhoje.com/"

# Requisição e parsing
resposta = requests.get(url)
soup = BeautifulSoup(resposta.text, "html.parser")

#Busca o campo do valor

campo_valor = soup.find("input", {"id":"nacional"})

if (campo_valor):
    valor = campo_valor.get("value")
    print (f"Cotação do Dólar: R$ {valor}")
    print ("Tipo do valor:", type(valor))
else:
    print("Não foi possível encontrar a cotação!")

real = float(input("Quantos reais?"))
valor = valor.replace(",", ".")
valorF = float(valor)
resultado = real / valorF
print (f"Essa quantia vale {resultado:.2f} dólares")
