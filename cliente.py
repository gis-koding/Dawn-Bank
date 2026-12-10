from biblioteca import cpf_com_pontinhos
#from conta import Conta_Poupança, Conta_Corrente

'''atualização da etapa 5.1: atualizar cadastro, CADASTRAR CONTA - adiciona na lista do cliente, n contas -, 
REMOVER CONTA, GET CONTAS é o nosso listar contas.'''

class Cliente:
    def __init__(self, nome, cpf, telefone, email):
        self.nome = nome
        self.cpf = cpf_com_pontinhos(cpf) 
        self.telefone = telefone #novo
        self.contas = [] #1 cliente pode ter N contas e as contas ficam na lista do json
        self.email = email #novo 

    def atualizar_cadastro(self, nome = None, cpf = None, telefone = None, email = None):
        '''Novo método: Cadastro cliente agora fica aqui nos métodos de Cliente. 
        Se tiver dado a cadastrar, o if recebe não vazio e passa/atualiza'''
        if nome:
            self.nome = nome
        if cpf:
            self.cpf = cpf_com_pontinhos(cpf)
        if telefone:
            self.telefone = telefone
        if email:
            self.email = email

    def adicionar_conta(self, conta):
        self.contas.append(conta)

    def remover_conta(self, numconta): 
        '''NOVO MÉTODO: PRECISO CHECAR NUMCONTA pq no diagrama de classes está como numero'''
        for conta in self.contas:
            if numconta == conta.numero:
                self.contas.remove(conta)
                return #retorna void; 

    def get_contas(self):
        '''devolve a lista de contas do cliente'''
        return self.contas #lista de contas

    def get_meses(self):
        '''devolve a lista de meses de transacoes'''

        meses = []
        for conta in self.get_contas():
            for transacao in conta.transacoes.transacoes:
                mes = transacao['data']
                mes = mes[:7] #str

                if mes not in meses:
                    meses.append(mes)

        return sorted(meses) #ordem crescente

    def to_dict(self):
        '''transforma o objeto em dicionário'''
        dados = {"nome": self.nome, "cpf": self.cpf, "telefone": self.telefone, "email": self.email, 
                 "contas": [conta.to_dict() for conta in self.contas]}
        return dados