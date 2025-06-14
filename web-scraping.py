from bs4 import BeautifulSoup
import requests
import pandas as pd #Import the Pandas Library

url = "https://quotes.toscrape.com/"
html = requests.get(url).text
#print(html)
soup = BeautifulSoup(html,"html.parser")

quote_list = []

for quote in soup.find_all("span", class_="text"):
    #print (quote.text)
    quote_list.append(quote.text)

#print(quote_list)

#Create a pandas DataFrame from the list of quotes
df = pd.DataFrame(quote_list,columns=["Quote"])
#print (df)

#Export the DataFrame to a csv file
df.to_csv("quotes.csv", index=False)