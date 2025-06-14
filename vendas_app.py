import pandas as pd

vendas_janeiro = pd.read_csv("vendas_janeiro.csv", sep = ';')
vendas_fevereiro = pd.read_csv("vendas_fevereiro.csv", sep = ';')

vendas_janeiro.columns = vendas_janeiro.columns.str.lower().str.replace(' ', '_')
vendas_janeiro = vendas_janeiro.dropna()
vendas_janeiro['data_venda'] = pd.to_datetime(vendas_janeiro['data_venda'])

vendas_fevereiro.columns = vendas_fevereiro.columns.str.lower().str.replace(' ', '_')
vendas_fevereiro = vendas_fevereiro.dropna()
vendas_fevereiro['data_venda'] = pd.to_datetime(vendas_fevereiro['data_venda'])

total_janeiro = vendas_janeiro['valor'].sum()
total_fevereiro = vendas_fevereiro['valor'].sum()

print(f"Total de vendas em Janeiro: {total_janeiro}")
print(f"Total de vendas em Fevereiro: {total_fevereiro}")
#1
