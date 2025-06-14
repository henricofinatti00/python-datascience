import requests

url = "https://api.open-meteo.com/v1/forecast?latitude=-23.55&longitude=-46.63&current=temperature_2m,wind_speed_10m"
resposta = requests.get(url)
dados = resposta.json()

print("Temperatura:", dados['current']['temperature_2m'],"ºC")
print("Vento:", dados['current']['wind_speed_10m'],"km/h")