import streamlit as st
import pandas as pd

#Leitura dos arquivo necessários

CRAS = 'https://aplicacoes.mds.gov.br/sagi/servicos/equipamentos?q=tipo_equipamento:CRAS&wt=csv&fl=id_equipamento,ibge,uf,cidade,nome,responsavel,telefone,endereco,numero,complemento,referencia,bairro,cep,georef_location,data_atualizacao&rows=999999999'
# id_equipamento,ibge,uf,cidade,nome,responsavel,telefone,endereco,numero,complemento,referencia,bairro,cep,georef_location,data_atualizacao 

CREAS = 'https://aplicacoes.mds.gov.br/sagi/servicos/equipamentos?q=tipo_equipamento:CREAS&wt=csv&fl=id_equipamento,ibge,uf,cidade,nome,responsavel,telefone,endereco,numero,complemento,referencia,bairro,cep,georef_location,data_atualizacao&rows=999999999'
CENTROPOP = 'https://aplicacoes.mds.gov.br/sagi/servicos/equipamentos?q=tipo_equipamento:%22CENTRO%20POP%22&wt=csv&fl=id_equipamento,ibge,uf,cidade,nome,responsavel,telefone,endereco,numero,complemento,referencia,bairro,cep,georef_location,data_atualizacao&rows=999999999'


@st.cache_data
def carrega_cras():
    cras = pd.read_csv(CRAS)
    return cras

@st.cache_data
def carrega_creas():
    creas = pd.read_csv(CREAS)
    return creas

@st.cache_data
def carrega_centropop():
    centropop = pd.read_csv(CENTROPOP)
    return centropop

estado_regiao = pd.read_csv('estado_regiao.csv')

cras = carrega_cras()
creas = carrega_creas()
centropop = carrega_centropop()

#print(cras.head(10))

lat_lon = cras['georef_location'].str.split("\\,", n=1, expand=True).dropna()
lat_lon.columns = ['lat','lon']
lat_lon['lat'] = lat_lon['lat'].apply(lambda x: x.rstrip('\\'))

lat_lon['lat'] = lat_lon['lat'].astype(float)
lat_lon['lon'] = lat_lon['lon'].astype(float)





#Cria as tabelas para os filtros laterais

lista_equipamentos = ['CRAS', 'CREAS','CentroPOP']
lista_uf = list(cras['uf'].unique())
lista_cidade = list(cras['cidade'])
lista_regiao = estado_regiao['Região'].unique()

## Cria os filtros na barra lateral
st.sidebar.header('Focalização')
lista_equip = st.sidebar.multiselect('Escolha os equipamentos',lista_equipamentos)
lista_regioes = st.sidebar.multiselect('Escolha a Região', lista_regiao)

for regiao in lista_regioes:
    lista_uf = estado_regiao[estado_regiao['Região'] == regiao]['Sigla']
lista_ufs = st.sidebar.multiselect('Escolha a Unidade Federativa', lista_uf)

for uf in lista_ufs:
    lista_cidade = cras[cras['uf'] == uf]['cidade'].unique()
lista_cidades = st.sidebar.multiselect('Escolha a cidade', lista_cidade)

## Cria os dados necessários



#Apresenta os cabeçalhos

st.write('''
         # Equipamentos da Vigilância Social
         Fonte dos dados - https://dados.gov.br/dados/organizacoes/visualizar/ministerio-do-desenvolvimento-e-assistencia-social-familia-e-combate-a-fome
''')

#st.line_chart(dados)


st.write('Total de CRAS', cras['id_equipamento'].count())

st.write('Total de CREAS', creas['id_equipamento'].count())

st.write('Total de CentroPOP', centropop['id_equipamento'].count())


st.map(lat_lon)

st.table(lat_lon)
