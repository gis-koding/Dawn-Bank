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

        print("\n--- DEBUG SALDOS ---")

        for conta in contas:
            print("Classe:", type(conta).__name__)
            print("Número:", conta.numero)
            print("Saldo:", conta.saldo)
            print("Tipo do saldo:", type(conta.saldo))
            print("Dicionário:", conta.to_dict())

        dados_cliente = {}
        contas_dict = []

        # preenchendo o dict
        for Conta in contas:
            conta = Conta.to_dict() # [{},{}]
            contas_dict.append(conta)

       
        for conta in contas_dict:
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

    def plot_movimentacao_mensal(self,cliente):

        meses = cliente.get_meses()
        entradas = []
        saidas = []

        contas = cliente.get_contas()
        for mes in meses:
            contas_entradas = 0 #somando pra juntar as contas em 2 resultados
            contas_saidas = 0

            for conta in contas:
                contas_entradas += conta.transacoes.entradas(mes)
                contas_saidas += conta.transacoes.saidas(mes)
        
            entradas.append(contas_entradas)
            saidas.append(contas_saidas)

        # Consolidando transações
        df_movimentacao = pd.DataFrame({
        'Mês': meses,
        'Entradas (Depósitos/Pix)': entradas, # Soma de setembro
        'Saídas (Saques/Pagamentos)': saidas
        })

        # O Plotly prefere dados "longos" (melted) para gráficos agrupados
        df_long = df_movimentacao.melt(id_vars='Mês', var_name='Tipo', value_name='Valor (R$)')

        fig = px.bar(df_long, x='Mês', y='Valor (R$)', color='Tipo', barmode='group',
                 title='Movimentação Financeira Mensal',
                 color_discrete_map={'Entradas (Depósitos/Pix)': 'green',
                                     'Saídas (Saques/Pagamentos)': 'red'})
        
        return fig.to_html(full_html=False, include_plotlyjs=False)


    def plot_evolucao_temporal(self,cliente):
            
        dados_datas = []
        transacoes = []
        for conta in cliente.get_contas():
            transacoes.extend(conta.transacoes.transacoes) #extend pq adiciona CADA transacao
        for transacao in transacoes: #percorre entre pop e corn
            if transacao["data"] not in dados_datas: # data nao rep
                dados_datas.append(transacao["data"])


        dados_valores = []
        for data in dados_datas:
            total_dia = 0
            for transacao in transacoes:
                if transacao["data"] == data:

                    if transacao["tipo"] in {"DEPOSITO", "PIX_RECEBIDO"}:
                        total_dia += transacao["valor"]
                    else:
                        total_dia -= transacao["valor"]
            dados_valores.append(total_dia)

        datas = pd.to_datetime(sorted(dados_datas))
        valores = dados_valores

        meses = cliente.get_meses()
        entradas = []
        saidas = []
        
        contas = cliente.get_contas()
        for mes in meses:
            contas_entradas = 0 #somando pra juntar as contas em 2 resultados
            contas_saidas = 0
        
            for conta in contas:
                contas_entradas += conta.transacoes.entradas(mes)
                contas_saidas += conta.transacoes.saidas(mes)

            entradas.append(contas_entradas)
            saidas.append(contas_saidas)

        total_movimentado = sum(entradas) - sum(saidas)
        saldo_atual = sum([conta.saldo for conta in cliente.get_contas()])
        saldo_inicial = saldo_atual - total_movimentado

        print("DATAS:", datas)
        print("VALORES:", valores)
        print("SALDO INICIAL:", saldo_inicial)
        print("SALDO ATUAL:", saldo_atual)
        print("TOTAL MOVIMENTADO:", total_movimentado)

        df = pd.DataFrame({'Data': datas, 'Movimentação': valores}).sort_values('Data')
        df['Saldo Acumulado'] = df['Movimentação'].cumsum() + saldo_inicial #descobrir ne 

        fig = px.line(df, x='Data', y='Saldo Acumulado', markers=True,
                  title='Evolução do Saldo ao Longo do Tempo',
                  color_discrete_sequence=['purple'])

        fig.update_layout(xaxis_title='Período', yaxis_title='Saldo (R$)')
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




