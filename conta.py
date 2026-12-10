from flask import flash
from abc import ABC, abstractmethod
from biblioteca import * #acho q nem precisa mais desse import
from datetime import date, datetime #para conseguir datas atuais e nomes mais facil


class Conta(ABC):
    def __init__(self,numero,saldo,agencia):
        self._numero = numero
        self._saldo = saldo
        self._agencia = agencia
        self.transacoes = Transacoes() #integra transacoes em conta

    '''REVISAR: olhar no código se ainda há necessidade das propriedades'''
    @property
    def numero(self):
        return self._numero

    @property
    def numconta(self):
        return self._numero

    @property
    def saldo(self):
        return self._saldo
    
    def deposito(self, valor):
        #valor não é atributo, definido toda vez que chamarmos a funcao
        if valor <= 0:
            flash("Valor inválido.", "danger")
        else:
            self._saldo += valor
            self.transacoes.registrar("DEPOSITO", valor)
            flash(f"Depósito concluído!", "success")

    @abstractmethod
    def saque(self,valor):
        pass

    def get_saldo(self):
        return self._saldo

    #metodo livre
    @abstractmethod
    def pix(self,valor,conta_destino):
        pass


class Conta_Corrente(Conta):
    def __init__(self, numero, saldo, agencia, 
                 limiteChequeEspecial=200,tarifaMensal=0.02):
        super().__init__(numero, saldo, agencia)
        self.limiteChequeEspecial = limiteChequeEspecial
        self.tarifaMensal = tarifaMensal
        self.chavesPix = []
        #limite cheque especial é um saldo separado que só pode ser usado quando saldo é menor do que o valor da op
    
    def saque(self, valor):
        if valor <= 0:
            flash("Valor inválido.", "danger")
        elif valor > (self._saldo + self.limiteChequeEspecial):
            flash("Saldo e cheque especial insuficientes.", "danger")
        else:
            self._saldo -= valor
            # Se o saldo ficou negativo, significa que usou o cheque especial
            if self._saldo < 0:
                self.limiteChequeEspecial += self._saldo # O especial paga a diferença
                self._saldo = 0
                self.transacoes.registrar('SAQUE',valor)
                flash(f"Saque realizado com sucesso (usando cheque especial)!", "success")
            else:
                self.transacoes.registrar('SAQUE',valor)
                flash(f"Saque realizado com sucesso!", "success")

    def cobrar_tarifa_mensal(self):
        self.saque(self.tarifaMensal)
        self.transacoes.registrar("PAGAMENTO", self.tarifaMensal)

    def emitir_extrato(self):
        return {
            "numero": self._numero,
            "saldo": self._saldo,
            "transacoes": self.transacoes.to_dict()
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
        elif valor > (self._saldo + self.limiteChequeEspecial):
            flash("Saldo insuficiente para transferência.", "danger")
        else:
            self._saldo -= valor
            if self._saldo < 0:
                self.limiteChequeEspecial += self._saldo
                self._saldo = 0
            conta_destino._saldo += valor 
            self.transacoes.registrar('PIX_ENVIADO',valor)
            conta_destino.transacoes.registrar('PIX_RECEBIDO',valor)
            flash(f"Pix enviado com sucesso!", "success")
    
    def to_dict(self):
        return {
        "tipo": "ContaCorrente",
        "numero": self._numero,
        "saldo": self._saldo,
        "limiteChequeEspecial": self.limiteChequeEspecial,
        "tarifaMensal": self.tarifaMensal,
        "chavesPix": self.chavesPix,
        "transacoes": self.transacoes.to_dict()
    }

class Conta_Poupança(Conta):
    def __init__(self, numero, saldo, agencia, taxaRendimento=0.05):
        super().__init__(numero, saldo, agencia)
        self.taxaRendimento = taxaRendimento

    def saque(self, valor):
        if valor <= 0:
            flash("Valor inválido para saque.", "danger")
        elif valor > self._saldo:
            flash("Saldo insuficiente para saque.", "danger")
        else:
             self._saldo -= valor
             self.transacoes.registrar('SAQUE',valor)
             flash(f"Saque realizado com sucesso!", "success")
    
    def aplicar_rendimento(self,meses):
        rendimento = calcular_juros_compostos(self._saldo,self.taxaRendimento,meses)
        self._saldo += rendimento

    def consultar_projecao_rendimento(self,meses):
        rendimento = calcular_juros_compostos(self._saldo,self.taxaRendimento,meses)
        return self._saldo + rendimento

    def resgate_total(self):
        saldo = self._saldo
        self._saldo = 0
        return saldo

    def pix(self, valor, conta_destino):
            if valor <= 0:
                flash("Valor inválido para transferência.", "danger")
            elif valor > self._saldo:
                flash("Saldo insuficiente para transferência.", "danger")
            else:
                self._saldo -= valor
                conta_destino._saldo += valor 
                self.transacoes.registrar('PIX_ENVIADO',valor)
                conta_destino.transacoes.registrar('PIX_RECEBIDO',valor)
                flash(f"Pix de R$ {valor:.2f} enviado com sucesso!", "success")

    def to_dict(self):
        return {
        "tipo": "ContaPoupanca",
        "numero": self._numero,
        "saldo": self._saldo,
        "taxaRendimento": self.taxaRendimento,
        "transacoes": self.transacoes.to_dict()
    }



class Transacoes:
    '''Responsável por GUARDAR as movimentações'''
    def __init__(self):
        self.transacoes = []
        
    def registrar(self, tipo, valor):
        transacao = {
            "tipo": tipo,
            "valor": valor,
            "data": date.today().isoformat()
        }
        self.transacoes.append(transacao)

    def to_dict(self):
        return self.transacoes

    def entradas(self, mes):

        entradas = {"DEPOSITO", "PIX_RECEBIDO"}
        total = 0
        
        for transacao in self.transacoes:
            data = datetime.fromisoformat(transacao["data"]) #tranforma a data do iso em objeto datetime 
            if data.month == mes: #.MONTH pega o mes e compara
                if transacao["tipo"] in entradas: #principal
                    total += transacao["valor"]
        return total

    def saidas(self, mes):

        saidas = {"SAQUE","PAGAMENTO","PIX_ENVIADO"}
        total = 0

        for transacao in self.transacoes:
            data = datetime.fromisoformat(transacao["data"])
            if data.month == mes:
                if transacao["tipo"] in saidas:
                    total += transacao["valor"]
        return total


