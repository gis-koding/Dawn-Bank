import json
import os 

arquivo_json = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dados_bancarios.json") 
'''aqui ele só vai ler o arq dados_bancarios, depois preciso alterar para ler qlq arqv'''

def ler_json():
    '''Faz a leitura do arquivo do json com o caminho do os'''
    with open(arquivo_json, "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)

def salvar_json(dados_bank):
    with open(arquivo_json, "w", encoding="utf-8") as arquivo:
        json.dump(dados_bank, arquivo, ensure_ascii=False, indent=2)
'''indent = identação do json, para ficar visualmente melhor'''


def decimal_ao_jeito_brasileiro(numero): 
    return float(numero.replace(",",".")) 

def cpf_com_pontinhos(cpf):
    '''recebe o cpf, limpa, confere se tem 11 digitos e são todos numeros, 
    retorna concatenado de str com a formatação do json'''
    cpf_formatado = cpf.replace(".","").replace("-","").replace(" ", "") #com ponto -> sem ponto, limpissimo
    if len(cpf_formatado) != 11 or not cpf_formatado.isdigit():
        return cpf #só numero e com 11 digitos
    return cpf_formatado[:3] + "." + cpf_formatado[3:6] + "." + cpf_formatado[6:9] + "-" + cpf_formatado[9:]

def calcular_juros_compostos(capital,taxa,periodo): #taxa em decimais
    return capital * (1 + taxa) ** periodo

'''reformulando o cpf com pontinhos: recebe 123.456.789-68 como str continua como str:
return cpf.replace(".","").replace("-","").replace(" ", "") #com ponto -> sem ponto, limpissimo'''




'''obs: optei por import os por segurança na hora da apresentação final do projeto, para o caminho do arquivo
old biblioteca!!!!!!!!!!!!!

import json

DADOSCL = 'clientes.json'
DADOSCO = 'contas.json' #dicionário {"numconta":{}}

def salvar_clientes(REGISTRO):
    #Salva em clientes.json os dados atualizados.
    with open(DADOSCL, "w", encoding="utf-8") as arquivo: 
        json.dump(REGISTRO, arquivo, indent=4, ensure_ascii=False)
              
def acessar_clientes():
    #Retorna o dicionario mais recente.#
    if DADOSCL == {}:
        return {}
    with open(DADOSCL, "r",encoding="utf-8") as arquivo:
        return json.load(arquivo) #load = le o arqv json

def decimal_ao_jeito_brasileiro(numero): #zero criatividade para criar essa func
    return float(numero.replace(",",".")) #decimal com virgula -> decimal com ponto

def cpf_com_pontinhos(cpf):
    return cpf.replace(".","").replace("-","").replace(" ", "") #com ponto -> sem ponto, limpissimo

def salvar_contas(REGISTRO):
    #Salva em contas.json os dados atualizados.
    with open(DADOSCO, "w", encoding="utf-8") as arquivo: 
        json.dump(REGISTRO, arquivo, indent=4, ensure_ascii=False)
              
def acessar_contas():
    #Retorna o dicionário mais recente.
    if DADOSCO == {}:
        return {}
    with open(DADOSCO, "r",encoding="utf-8") as arquivo:
        return json.load(arquivo) #load = le o arqv json'''