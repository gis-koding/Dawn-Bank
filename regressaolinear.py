import numpy as np
import statsmodels.api as sm


'''ideia principal: preciso de saldo (eixo y) e dias (eixo x), 
cada ponto (x,y) representa um dia e o saldo desse dia, a regressão linear vai ser a reta que vai ligar esses pontos
a observação importante: uma reta precisa de dois pontos para existir kkkkkkk'''

'''outra observação importante: o statsmodels precisa ser instalado pip install statsmodels'''

def regressao_linear(conta):
    '''
    Regressão linear simples OLS das tendencias de saldo dos clientes.
    '''
   
    transacoes = conta.transacoes.transacoes #pego essa lista de dicionários que está guardada no objeto transacoes
    '''passos: o 1º transacoes pega o obj. da classe Transacoes; o 2º pega a lista de dicionários desse objeto'''
    if len(transacoes) < 2: #precisa de dois pontos para a reta
        return "Dados insuficientes para analisar tendência."
    
    '''os dias estão como no colab, só mudei o tamanho das transacoes+1 
    pq o arange funciona parecido -maisoumenos- com o range do for i in range blablabla - pega o final menos um'''

    dias_passados = np.arange(1, len(transacoes)+1) #é meu eixo x 
    saldos = [] #vai compor o eixo y
    saldo_acumulado = 0 #importante para não interferir no valor do saldo

    #esse for é mais para adc novos saldos no eixo y e fazer o acomapnhamento
    for transacao in transacoes:
        tipo = transacao.get("tipo", "") #pega do dicionário do json que as chaves são "tipo, valor e data"
        valor = transacao.get("valor", 0)

        '''if simples: se é dinheiro saindo, diminui o valor, saque pag e pix'''
        gastos = ["SAQUE", "PAGAMENTO", "PIX_ENVIADO"]
        if tipo in gastos:
            saldo_acumulado -= valor
        else: #o else considera o depósito = conta recebe dinheiro
            saldo_acumulado += valor
            
        saldos.append(saldo_acumulado) #acrescenta o saldo acumulado nos saldos de cada conta

    '''aqui é a artimanha/ferramenta que a gente tem com o numpy, ele transforma um array do python em um vetor/array/lista algo assim'''
    saldos = np.array(saldos)

    '''usei o statsmodels presente no colab:'''
    X = sm.add_constant(dias_passados) # Adiciona a constante (intercepto)
    modelo = sm.OLS(saldos, X)
    resultado = modelo.fit()
    inclinacao = resultado.params[1] # Coeficiente angular da reta y=ax+b

    '''tópico para aparecer no html, eu supus os três casos da função afim: crescente, decrescente e constante'''
    if inclinacao > 0: #inclinação positiva = conta crescendo $$$$
        return f"Diagnóstico de Backend: Tendência POSITIVA. Crescimento médio de R$ {inclinacao:.2f}/dia."
    elif inclinacao < 0: #inclinação neg. = conta caindo $
        return f"Diagnóstico de Backend: Tendência NEGATIVA. Alerta decrescimo médio de: R$ {inclinacao:.2f}/dia."
    else:
        return "Diagnóstico de Backend: Tendência CONSTANTE. O saldo está se mantendo constante"