'''revisar esses comentários antes:'''
#CadastroCliente integrado em AdicionarCliente => ok, adicionar_cliente é um método em agencia
#AdicionarCliente, ListarClientes, ValidarCPF, Listagem dos clientes/conta e buscas por cpf/conta é função da agencia.
# => ListarClientes está no html de agencia; 
#Seção: Edição de Perfil - dados, mudança de titular e excluir
from biblioteca import cpf_com_pontinhos

'''atualização da etapa 5.1: atualizar cadastro, CADASTRAR CONTA - adiciona na lista do cliente, n contas -, 
REMOVER CONTA, GET CONTAS é o nosso listar contas. 
Precisa verificar numconta e numero (daconta) - atributo de conta e verificar esses comentários iniciais'''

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
            if numconta == conta.numconta:
                self.contas.remove(conta)
                return #retorna void; 

    def get_contas(self):
        '''devolve a lista de contas do cliente'''
        return self.contas #lista de contas

    def to_dict(self):
        '''transforma o objeto em dicionário'''
        dados = {"nome": self.nome, "cpf": self.cpf, "telefone": self.telefone, "email": self.email}
        if self.contas: # Se o cliente tiver pelo menos uma conta, pega o número da primeira
            dados["numconta"] = self.contas[0].numconta
        return dados