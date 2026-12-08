"para distribuir melhor funções da agência"

class Relatorios:
    def __init__(self, agencia):
        self.agencia = agencia

    #Seção: Avaliação Individual (etapa 6)

    #1: PEGAR O CLIENTE
    #2: PEGAR AS CONTAS
    #3: PEGAR AS TRANSAÇOES DAS CONTAS
    #4: CLASSIFICAR AS TRANSAÇÕES EM ENTRADA E SAIDA
    #5: COPIAR E COLAR O CODIGO DO COLAB DOS TRES GRAFICOS 
    #6: ENVIAR PRA ROTA E PRO HTML

    #Seção: Avaliação Geral

    def numero_de_clientes(self):
        return len(self.clientes)

    #etapa 4
    def numero_de_contas(self):
        return len(self.todas_as_contas())

    def contas_saldo_positivo(self):
        return [conta for conta in self.todas_as_contas() if conta.saldo > 0]
    #cada conta é um objeto Conta; o saldo vem de conta.saldo

    def maior_menor_saldo(self):
        contas = self.todas_as_contas()
        if not contas:  # se a lista estiver vazia
            print("Nenhuma conta cadastrada!")
            return None

        saldos = [conta.saldo for conta in contas] #extraio os saldos

        maior_saldo = max(saldos)
        menor_saldo = min(saldos)

        for conta in self.todas_as_contas():
            if conta.saldo == maior_saldo:
                maior = conta
            if conta.saldo == menor_saldo:
                menor = conta

        return maior, menor

    def saldo_total(self):
        contas = self.todas_as_contas()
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
