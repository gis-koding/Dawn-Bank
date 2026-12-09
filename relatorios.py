from agencia import *
import plotly.express as px
import pandas as pd
import numpy as np
'''Para distribuir melhor funções da agência'''

class Relatorios:
    '''Recebe uma lista de agencias, calcula as estatisticas e gera graficos.'''
    def __init__(self, agencias):
        self.agencias = agencias #recebe uma lista de agencias


    
    #Seção: Avaliação Individual (etapa 6)
 


    def plot_distribuicao_contas(self, cliente):

        contas = cliente.get_contas() #objetos
        dados_cliente = {}

        # preenchendo o dict
        for Conta in contas:
            conta = Conta.to_dict() # [{},{}]
            dados_cliente[conta.get("tipo")] = conta.get("saldo") #{"tipo": saldo, "tipo": saldo}

        df = pd.DataFrame({
        'Conta': list(dados_cliente.keys()),
        'Saldo': list(dados_cliente.values())
        })

        fig = px.pie(df, values='Saldo', names='Conta',
                 title=f'Distribuição de Patrimônio - {cliente.nome}',
                 color_discrete_sequence=['#4CAF50', '#2196F3'],
                 hole=0.3) # Adiciona um estilo "donut" moderno


        #full_html cria uma pag inteira
        #include_plotlyjs inclui java script na biblioteca plotly
        return fig.to_html(full_html=False, include_plotlyjs=False)




    #Seção: Avaliação Geral



    '''MÉTODOS DA ETAPA 4'''
    def numero_de_clientes(self):
        return len(self.agencias.todos_os_clientes())

    def numero_de_contas(self):
        return len(self.agencias.todas_as_contas())

    def numero_de_agencias(self): #metodo complementar da etapa 6
        return len(self.agencias.todas_as_agencias())

    def contas_saldo_positivo(self):
        #return [conta for conta in self.agencias.todas_as_contas() if conta.saldo > 0]
        return list(filter(lambda conta: conta.saldo > 0, self.agencias.todas_as_contas()))
    #cada conta é um objeto Conta; o saldo vem de conta.saldo

    def maior_menor_saldo(self):
        contas = self.agencias.todas_as_contas()
        if not contas:  # se a lista estiver vazia
            print("Nenhuma conta cadastrada!")
            return None

        saldos = [conta.saldo for conta in contas] #extraio os saldos

        maior_saldo = max(saldos)
        menor_saldo = min(saldos)

        for conta in self.agencias.todas_as_contas():
            if conta.saldo == maior_saldo:
                maior = conta
            if conta.saldo == menor_saldo:
                menor = conta

        return maior, menor

    def saldo_total(self):
        contas = self.agencias.todas_as_contas()
        if not contas:
            print("Nenhuma conta cadastrada!")
            return None
 
        saldos = [conta.saldo for conta in contas]
        return sum(saldos)
 
    def saldo_medio(self):
        total = self.saldo_total()
        if total is None:
            return None
        return total / self.numero_de_contas()

    def to_dict(self):

        resultado = self.maior_menor_saldo()
        if resultado is None: #sem contas
            maior, menor = None, None
        else:
            maior, menor = resultado

        return {
            "total_agencias": self.numero_de_agencias(),
            "total_clientes": self.numero_de_clientes(),
            "total_contas": self.numero_de_contas(),
            "total_saldos": self.saldo_total(),
            "media_saldos": self.saldo_medio(),
            "agencias": self.agencias.todas_as_agencias(),
            "clientes": self.agencias.todos_os_clientes(),
            "contas": self.agencias.todas_as_contas(),
            "contas_saldo_positivo": self.contas_saldo_positivo(),
            "maior_saldo": maior,
            "menor_saldo": menor
        }




