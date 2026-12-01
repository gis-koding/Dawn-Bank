import json
import os 

arquivo_json = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dados_bancarios.json") 
'''nova atualização: 30/11/2026, novos testes com o json'''

def ler_json():
    '''Faz a leitura do arquivo do json com o caminho do os'''
    with open(arquivo_json, "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)

def decimal_ao_jeito_brasileiro(numero): 
    return float(numero.replace(",",".")) 

def cpf_com_pontinhos(cpf):
    cpf_formatado = cpf.replace(".","").replace("-","").replace(" ", "") #com ponto -> sem ponto, limpissimo
    if len(cpf_formatado) != 11 or not cpf_formatado.isdigit():
        return cpf 
    return cpf_formatado[:3] + "." + cpf_formatado[3:6] + "." + cpf_formatado[6:9] + "-" + cpf_formatado[9:]


'''
#não usamos mais esses testes na etapa 5
#vou deixar aqui as funções que eu quero testar
def decimal_ao_jeito_brasileiro(numero): #zero criatividade para criar essa func
    return float(numero.replace(",",".")) #decimal com virgula -> decimal com ponto

def ValidarCPF(cpf):
    cpf = cpf.replace(".","").replace("-","").replace(" ", "")
    if len(cpf) != 11 or not cpf.isdigit():
        return False #não permitido
    #se for permitido, hora de verificar os dígitos
    digitos = []
    for numero in cpf: 
        digitos.append(int(numero))  #coloco os digitos cpf numa lista
    
    tudo_igual = True #flag, para mudar no for
    for inteiro in digitos:
        if digitos[0] != inteiro: 
            tudo_igual = False #checo se tem digitos diferentes; 
    if tudo_igual: 
        return False #não é válido !
    #primeira verificação, digito1
    soma = 0 
    peso = 10 #faz parte da soma, é 10 e decresce;
    for i in range(0,9): #do 1 ao 9
        soma += digitos[i] * peso
        peso -= 1 #para decrescer o 10
    resto1 = soma % 11 #mesma etapa 
    if resto1 < 2:
        digito1 = 0 #primeiro digito verificador
    else:
        digito1 = 11 - resto1
    
    #segunda verificação, para digito2
    soma2 = 0
    peso2 = 11
    for a in range(0,10):
        soma2 += digitos[a] * peso2
        peso2 -= 1
    resto2 = soma2 % 11 
    if resto2 < 2:
        digito2 = 0 #segundo digito verificador
    else:
        digito2 = 11 - resto2
                
    if digito1 == digitos[9] and digito2 == digitos[10]: #digito 10 e 11
        return True #é válido
    else:
        return False #não é válido'''