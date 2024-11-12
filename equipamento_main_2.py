import streamlit as st
import pandas as pd

#Leitura dos arquivo necessários
CRAS = 'https://aplicacoes.mds.gov.br/sagi/servicos/equipamentos?q=tipo_equipamento:CRAS&wt=csv&fl=id_equipamento,ibge,uf,cidade,nome,responsavel,telefone,endereco,numero,complemento,referencia,bairro,cep,georef_location,data_atualizacao&rows=999999999'
# id_equipamento,ibge,uf,cidade,nome,responsavel,telefone,endereco,numero,complemento,referencia,bairro,cep,georef_location,data_atualizacao 
CREAS = 'https://aplicacoes.mds.gov.br/sagi/servicos/equipamentos?q=tipo_equipamento:CREAS&wt=csv&fl=id_equipamento,ibge,uf,cidade,nome,responsavel,telefone,endereco,numero,complemento,referencia,bairro,cep,georef_location,data_atualizacao&rows=999999999'
#id_equipamento,ibge,uf,cidade,nome,responsavel,telefone,endereco,numero,complemento,referencia,bairro,cep,georef_location,data_atualizacao
CENTROPOP = 'https://aplicacoes.mds.gov.br/sagi/servicos/equipamentos?q=tipo_equipamento:%22CENTRO%20POP%22&wt=csv&fl=id_equipamento,ibge,uf,cidade,nome,responsavel,telefone,endereco,numero,complemento,referencia,bairro,cep,georef_location,data_atualizacao&rows=999999999'

@st.cache_data
def carrega_equip(equip):
    equip = pd.read_csv(equip)
    return equip

cras = carrega_equip(CRAS)
creas = carrega_equip(CREAS)
centropop = carrega_equip(CENTROPOP)


"""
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
"""
estado_regiao = pd.read_csv('estado_regiao.csv')

#cras = carrega_cras()
#creas = carrega_creas()
#centropop = carrega_centropop()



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
lista_cidades = lista_sidebar_cid = []

if lista_regioes != []:
    for regiao in lista_regioes:
        lista_sidebar_uf = estado_regiao[estado_regiao['Região'] == regiao]['Sigla'].unique()

lista_ufs = st.sidebar.multiselect('Escolha a Unidade Federativa', lista_sidebar_uf)

if lista_ufs != []:
    for uf in lista_ufs:
        lista_sidebar_cid = cras[cras['uf'] == uf]['cidade'].unique()
    lista_cidades = st.sidebar.multiselect('Escolha a cidade', lista_sidebar_cid)

#Apresenta os cabeçalhos da barra lateral
st.write('''
         # Equipamentos da Vigilância Social
''')

total_cras = 'Total de CRAS -- ' + str(cras['id_equipamento'].count()) + ' Total de CREAS -- ' + str(creas['id_equipamento'].count()) + ' Total de CentroPOP - ' + str(centropop['id_equipamento'].count())
st.write(total_cras)

## Cria os cabeçalhos das seleções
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

## Cria lista de estados por região selecionada
sel_ufs_reg = map_cras = []
for reg_sel in lista_regioes:
    sel_ufs_reg = sel_ufs_reg + estado_regiao.loc[estado_regiao['Região'] == reg_sel, 'Sigla'].tolist()
    
# Contabiliza os valores na focalização
sel_cras = 0
map_cras = []
if lista_cidades != []:
    for cid_sel in lista_cidade:
        for cid_cras in lista_cidades:
            if cid_cras == cid_sel:
                sel_cras = sel_cras + 1
    map_cras = map_cras + cras.loc[cras['cidade'] == cid_cras, 'georef_location'].tolist()
elif lista_ufs != []:
    for uf_sel in lista_ufs:
        for uf_cras in lista_uf:
            if uf_cras == uf_sel:
                sel_cras = sel_cras + 1
    map_cras = map_cras + cras.loc[cras['uf'] == uf_cras, 'georef_location'].tolist()            
else:
    for reg_sel in sel_ufs_reg:
        for uf_cras in lista_uf:
            if reg_sel == uf_cras:
                sel_cras = sel_cras + 1


st.write('Total de CRAS selecionados ---    ', str(sel_cras))

# Converte o campo string georef_location em dois campos float lat e lon
lat_lon_cras = cras['georef_location'].str.split("\\,", n=1, expand=True).dropna()
lat_lon_cras.columns = ['lat','lon']
lat_lon_cras['lat'] = lat_lon_cras['lat'].apply(lambda x: x.rstrip('\\'))

lat_lon_cras['lat'] = lat_lon_cras['lat'].astype(float)
lat_lon_cras['lon'] = lat_lon_cras['lon'].astype(float)

cras['lat'] = lat_lon_cras['lat']
cras['lon'] = lat_lon_cras['lon']

print (map_cras)

st.map(lat_lon_cras)

st.table(map_cras)

st.write('''
         Fonte dos dados - https://dados.gov.br/dados/organizacoes/visualizar/ministerio-do-desenvolvimento-e-assistencia-social-familia-e-combate-a-fome
''')