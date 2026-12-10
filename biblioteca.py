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

#conversão de JSON = DADOS é da bibli
#de DADOS = OBJETOS é da agencia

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

def raiz_digital(numero):
    '''função para calcular o digito da conta, obedecendo o padrão do json'''
    numero = int(numero)
    if numero < 10:
        return numero #para salvar o digito da conta como string
    soma = (numero%10) + raiz_digital(numero // 10)
    return raiz_digital(soma)        