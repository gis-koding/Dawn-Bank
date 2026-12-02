from flask import flash
from abc import ABC, abstractmethod
from biblioteca import *
from datetime import date 
# para conseguir datas atuais


class Conta(ABC):
    def __init__(self,numero,saldo,agencia):
        self._numero = numero
        self._saldo = saldo
        self._agencia = agencia
    #os dados sao verificados antes de instanciar uma conta, diminuindo necessidade de verificar durante op

    def deposito(self, valor):
        #valor não é atributo, definido toda vez que chamarmos a funcao
        if valor <= 0:
            flash("Valor inválido.", "danger")
        else:
            self.saldo += valor
            flash(f"Depósito concluído!", "success")

    @abstractmethod
    def saque(self,valor):
        pass

    def get_saldo(self):
        return self.saldo

    #metodo livre
    @abstractmethod
    def pix(self,valor,saldo_destino):
        pass

    def registrar_transacoes(self,tipo,valor):
        self.transacoes.append({
            "tipo": tipo,
            "valor": valor,
            "data": date.today().isoformat()
        })

class Conta_Corrente(Conta):
    def __init__(self, numero, saldo, agencia, 
                 limiteChequeEspecial=200,tarifa_mensal=0):
        super().__init__(numero, saldo, agencia)
        self.limiteChequeEspecial = limiteChequeEspecial
        self.tarifaMensal = tarifa_mensal
        self.chavesPix = []
        self.transacoes = []
        #self.tipo = "corrente" para salvar no dict json 
        #limite cheque especial é um saldo separado que só pode ser usado quando saldo é menor do que o valor da op
    
    def saque(self, valor):
        if valor <= 0:
            flash("Valor inválido.", "danger")
        elif valor > (self.saldo + self.limiteChequeEspecial):
            flash("Saldo e cheque especial insuficientes.", "danger")
        else:
            self.saldo -= valor
            # Se o saldo ficou negativo, significa que usou o cheque especial
            if self.saldo < 0:
                self.limiteChequeEspecial += self.saldo # O especial paga a diferença
                self.saldo = 0
                flash(f"Saque de R$ {valor:.2f} realizado com sucesso (usou cheque especial)!", "success")
            else:
                flash(f"Saque de R$ {valor:.2f} realizado com sucesso!", "success")

    def cobrar_tarifa_mensal(self):
        self.sacar(self.tarifaMensal)
        self.registrar_transacoes("PAGAMENTO", self.tarifaMensal)

    def emitir_extrato(self):
        return {
            "numero": self._numero,
            "saldo": self._saldo,
            "transacoes": self.transacoes
        }
    
    def cadastrar_chave_pix(self,chave):
        if chave not in self.chavesPix:
            self.chavesPix.append(chave)
            return True
        else:
            return False

    def pix(self, valor, conta_destino):
        if valor <= 0:
            flash("Valor inválido para transferência.", "danger")
        elif valor > (self.saldo + self.limiteChequeEspecial):
            flash("Saldo insuficiente para transferência.", "danger")
        else:
            self.saldo -= valor
            if self.saldo < 0:
                self.limiteChequeEspecial += self.saldo
                self.saldo = 0
            conta_destino.saldo += valor 
            flash(f"Pix de R$ {valor:.2f} enviado com sucesso!", "success")

class Conta_Poupança(Conta):
    def __init__(self, numero, saldo, agencia, taxa_rendimento):
        super().__init__(numero, saldo, agencia)
        #self.tipo = "poupança" para salvar nos json 
        self.taxa_rendimento = taxa_rendimento
        self.transacoes = []

    def saque(self, valor):
        if valor <= 0:
            flash("Valor inválido para saque.", "danger")
        elif valor > self.saldo:
            flash("Saldo insuficiente para saque.", "danger")
        else:
             self.saldo -= valor
             flash(f"Saque de R$ {valor:.2f} realizado com sucesso!", "success")
    
    def aplicar_rendimento(self):
        rendimento = calcular_juros_compostos(self.saldo,self.taxa_rendimento,meses)
        self.saldo += rendimento

    def consultar_projecao_rendimento(self,meses):
        rendimento = calcular_juros_compostos(self.saldo,self.taxa_rendimento,meses)
        return self.saldo + rendimento

    def resgate_total(self):
        saldo = self.saldo
        self.saldo = 0
        return saldo

    def pix(self, valor, conta_destino):
            if valor <= 0:
                flash("Valor inválido para transferência.", "danger")
            elif valor > self.saldo:
                flash("Saldo insuficiente para transferência.", "danger")
            else:
                self.saldo -= valor
                conta_destino.saldo += valor 
                flash(f"Pix de R$ {valor:.2f} enviado com sucesso!", "success")
    