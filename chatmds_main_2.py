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

# Converte o campo string georef_location em dois campos float lat e lon
lat_lon = cras['georef_location'].str.split("\\,", n=1, expand=True).dropna()
lat_lon.columns = ['lat','lon']
lat_lon['lat'] = lat_lon['lat'].apply(lambda x: x.rstrip('\\'))
lat_lon['lat'] = lat_lon['lat'].astype(float)
lat_lon['lon'] = lat_lon['lon'].astype(float)
#Cria tabelas auxiliares
lista_norte = ['AC','AM','PA','RO','RR','AP','TO']
lista_nordeste =['CE','AL','BA','PB','RN','PE','PI','SE']
lista_sudeste = ['SP','RJ','MG']
lista_centro = ['DF','MT','MS','GO']
lista_sul = ['RS','SC','PR']

#Cria as tabelas para os filtros laterais
lista_equipamentos = ['CRAS', 'CREAS','CentroPOP']
lista_regiao = estado_regiao['Região']
lista_uf = list(cras['uf'])
lista_cidade = list(cras['cidade'])

## Cria os filtros na barra lateral
st.sidebar.header('Focalização')
lista_equip = st.sidebar.multiselect('Escolha os equipamentos', lista_equipamentos)
lista_sidebar_reg = estado_regiao['Região'].unique()
lista_regioes = st.sidebar.multiselect('Escolha a Região', lista_sidebar_reg)
lista_ufs = lista_sidebar_uf = []
if lista_regioes != []:
    for regiao in lista_regioes:
        lista_sidebar_uf = estado_regiao[estado_regiao['Região'] == regiao]['Sigla'].unique()
    lista_ufs = st.sidebar.multiselect('Escolha a Unidade Federativa', lista_sidebar_uf)
lista_sidebar_cid = lista_cidades = []
if lista_ufs != []:
    for uf in lista_ufs:
        lista_sidebar_cid = cras[cras['uf'] == uf]['cidade'].unique()
    lista_cidades = st.sidebar.multiselect('Escolha a cidade', lista_sidebar_cid)

#Apresenta os cabeçalhos da barra lateral
st.write('''
         # Equipamentos da Vigilância Social
''')
cab_regiao = cab_uf = cab_cidade =''

for reg in lista_regioes:
    cab_regiao = cab_regiao + reg + ' , ' 
st.write('Regiões selecionadas - ', cab_regiao)

for uf in lista_ufs:
    cab_uf = cab_uf + uf + ' ,  '
st.write('UFs selecionadas - ', cab_uf)

for cid in lista_cidades:
    cab_cidade = cab_cidade + cid + ' , '
st.write('Cidades selecionadas - ', cab_cidade)

## Cria os dados necessários para apresentação

# Contabiliza os valores na focalização
sel_cras = 0
if lista_cidades != []:
    for cid_sel in lista_cidade:
        for cid_cras in lista_cidades:
            if cid_cras == cid_sel:
                sel_cras = sel_cras + 1
elif lista_ufs != []:
    for uf_sel in lista_ufs:
        for uf_cras in lista_uf:
            if uf_cras == uf_sel:
                sel_cras = sel_cras + 1
else:
    for reg_sel in lista_regioes:
        for reg_cras in lista_regiao:
            if reg_cras == reg_sel:
                sel_cras = sel_cras + 1

#Cria lista de estados por região selecionada
sel_ufs_reg = []
for sel_reg in lista_regioes:
    print (sel_reg)
    for reg in estado_regiao['Região']:
        if sel_reg == reg:
            sel_uf_reg = estado_regiao[estado_regiao['Região'] == sel_reg]
            
            sel_ufs_reg.append(sel_uf_reg['Sigla'])

st.write('Total de CRAS selecionados', sel_cras)

st.write('Total de CRAS', cras['id_equipamento'].count())
st.write('Total de CREAS', creas['id_equipamento'].count())
st.write('Total de CentroPOP', centropop['id_equipamento'].count())

st.map(lat_lon)

#st.table(lat_lon)

st.write('''
         Fonte dos dados - https://dados.gov.br/dados/organizacoes/visualizar/ministerio-do-desenvolvimento-e-assistencia-social-familia-e-combate-a-fome
''')