'''agencia.py revisado para etapa final: redistribuindo responsabilidades'''

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from cliente import Cliente
from conta import Conta_Corrente, Conta_Poupança
import biblioteca
from biblioteca import cpf_com_pontinhos, salvar_json, raiz_digital

agencia = Blueprint('agencia', __name__)

#obs: as funções agora começam por minusculo por padronização (etapa anterior)
#etapa 5.1: os métodos estão no formato novo_formato_do_metodo

#obs2: classe agencia gerencia as contas e clientes de todas as agencias e 
#classe relatorios gerencia as estatisticas de todas as agencias



class Agencia:
    
    def __init__(self, numero="0001"): 
        #agência 0001 vira a padrão, para considerar as outras N agências e os novos clientes irem pra ela
        self.numero = numero
        self.clientes = []
        '''self.contas deixa de existir'''
        self.nome = "" 
        self.endereco = "" 
        '''novo: considerando N agencias'''
        self.agencias = [] #dados das agências
        self.agencia_do_cliente = {} #aqui, cada cliente recebe um numero de agência 
        '''agência do cliente é usado no salvar json para direcionar cada cliente a sua agência'''
        self.ultima_conta = 0 #maior conta



    #Seção: Admnistrador do banco


    def criar_gerente(self): 
        '''necessário para validação de só o gerente ter acesso aos relatórios e dados do banco!'''
        '''processo: consulta se já tem cadastro, se não, faz um novo, abre a conta e salva no json'''
        cadastro_gerente = Cliente("Administrador", "000.000.000-00", "(00)0000-0000", "gerente@dawnbank.com")
        gerente = self.buscar_cliente(cadastro_gerente.cpf)
        if gerente is None: #se não tiver cadastrado ainda
            self.adicionar_cliente(cadastro_gerente) 
            self.abrir_conta(cadastro_gerente, "corrente", saldo_inicial=10000)



    #Seção: Conversão de dados e objetos



    def carregar_json(self):
        '''Reorganiza de dados para objetos'''
        #Carrega todas as agencias do json, antes só pegava a primeira

        dados_json = biblioteca.ler_json() #Lê o arquivo quando inicia
        self.clientes = []   #Inicializa para reconstruir os objetos
        self.agencias = [] 
        self.agencia_do_cliente = {}
        self.ultima_conta = 0 # == maior conta

        '''clientes:'''
        for dados_da_agencia in dados_json:
            item = dict(dados_da_agencia) #copia dos dados da agencia num dicionário
            item.pop("clientes", None) 
            self.agencias.append(item)
            for dados_cliente in dados_da_agencia.get("clientes") or []:
                cliente = self._dict_para_cliente(dados_cliente)
                self.clientes.append(cliente)
                self.agencia_do_cliente[cliente] = dados_da_agencia["numero"] #aqui associa a agencia a sua respectiva cliente
       
        '''numero de agencia:'''
        if not self.agencias: #se vazio, adiciona a agencia 
            self.agencias.append({"numero": self.numero, "nome": "", "endereco":""})
        numeros_de_agencia_no_json = [agencia["numero"] for agencia in self.agencias] 
        '''aqui fica uma lista com os numeros da agencia do json'''
        
        if self.numero not in numeros_de_agencia_no_json: 
            self.numero = numeros_de_agencia_no_json[0]

        for item in self.agencias:
            if item["numero"] == self.numero:
                self.nome = item.get("nome", "")
                self.endereco = item.get("endereco", "")

        '''última parte: garantindo que novas contas tenham número de conta novo, sem repetir'''
        for conta in self.todas_as_contas():
            numero_limpo = conta.numero.split("-")[0] 
            '''pega o numero da conta e quebra em dois pelo -'''
            if int(numero_limpo) > self.ultima_conta:
                self.ultima_conta = int(numero_limpo)
                
        self.criar_gerente()
        '''garantindo que o gerente esteja no json no proximo ciclo'''

    def _dict_para_cliente(self, dados):
        '''De dicionario para objeto'''
        #funçao auxiliar de carregar_json

        cliente = Cliente(dados["nome"], dados["cpf"], dados["telefone"], dados["email"]) #cria o cliente com os dados pessoais
        for dados_conta in dados.get("contas") or []: #cada conta desse cliente
            conta = self._dict_para_conta(dados_conta) #cria corrente ou poupanca conforme o tipo
            if conta is not None: #tipo desconhecido volta None e a conta e ignorada
                cliente.adicionar_conta(conta)
        return cliente

    def _dict_para_conta(self, dados):
        '''De dicionario para objeto'''
        #funçao auxiliar de carregar_json

        if dados["tipo"] == "ContaCorrente":
            conta = Conta_Corrente(dados["numero"], dados["saldo"], self, dados["limiteChequeEspecial"], dados["tarifaMensal"])
            conta.chavesPix = dados["chavesPix"]
        elif dados["tipo"] == "ContaPoupanca":
            conta = Conta_Poupança(dados["numero"], dados["saldo"], self, dados["taxaRendimento"])            
        else:
            print(f"Conta {dados['numero']} ignorada: tipo desconhecido '{dados['tipo']}'.")
            return None
        conta.transacoes.transacoes = dados["transacoes"]
        #colocando a lista transacoes [] dentro do objeto transacoes
        return conta

    def salvar_json(self):
            '''agora salva TODAS as agencias no json'''
            biblioteca.salvar_json(self.to_dict())

    def to_dict(self):
        '''De objeto para dicionario'''
        lista_de_agencias = []
        for item in self.agencias: #primeiro for: entra nas agencias do json
            lista_de_clientes = [] 
            for cliente in self.clientes: #segundo for: percorre a lista de clientes daquela agencia
                if self.agencia_do_cliente.get(cliente, self.numero) == item["numero"]: #item = está indo na ordem do json
                    dados_cliente = cliente.to_dict() #os dados do cliente ficam no formato do json
                    for dados_conta in dados_cliente["contas"]: #agora percorre as contas de cada cliente, na ordem
                        dados_conta["agencia"] = item["numero"]
                    lista_de_clientes.append(dados_cliente)
            dados_agencia = dict(item) #cria um dicionário com as informações da agencia
            dados_agencia["clientes"] = lista_de_clientes #a chave clientes pega o valor da lista dos clientes do for
            lista_de_agencias.append(dados_agencia)
        return lista_de_agencias

        '''
        lista_clientes = []
        for cliente in self.clientes:
            lista_clientes.append({"nome": cliente.nome, "cpf": cliente.cpf, "telefone": cliente.telefone, 
                                   "email": cliente.email, "contas": [conta.to_dict() for conta in cliente.get_contas()]})
        return {"numero": self.numero, "nome": self.nome, "endereco": self.endereco, "clientes": lista_clientes}
'''



    #Seção: Abrir e Fechar Contas / Adicionar e Excluir Clientes



    '''!Novos métodos do diagrama de Classes!'''
    def adicionar_cliente(self, cliente):
        '''Adiciona cliente. Devolve o "cliente" ou "None" se já existia.'''
        cliente.cpf = cpf_com_pontinhos(cliente.cpf)
        if self.buscar_cliente(cliente.cpf) is not None:
            print("Cliente já cadastrado") #evita cliente repetido
            return None
        self.clientes.append(cliente)
        self.agencia_do_cliente[cliente] = self.numero #cliente novo vai para a agencia padrão 0001
        return cliente

    def adicionar_cliente_por_cpf(self, cpf):
        cliente = Cliente("", cpf_com_pontinhos(cpf), "", "")
        return self.adicionar_cliente(cliente)


    '''métodos das etapas anteriores:'''
    #cadastroclientes direto no html => etapa do diagrama de classes virou adicionar_cliente !
    "RESOLVER: SALDO INICIAL ZERADO"
    def abrir_conta(self, cliente, tipo, saldo_inicial=0.13):
        '''Antigo CriarConta, preciso para definir se corrente ou poupança !'''

        tipo = tipo.lower() #deixa tudo minusculo
        if tipo not in ("corrente", "poupanca", "poupança"):
            print(f"Tipo de conta '{tipo}' não é permitido.")
            return None

        self.ultima_conta += 1
        numero_base = str(self.ultima_conta) 
        digito = str(raiz_digital(numero_base)) #volta string para concatenar
        numero = numero_base + "-" + digito 
        '''eu só quis usar o raiz digital para ficar bonitinho'''

        if tipo == "corrente":
            nova_conta = Conta_Corrente(numero, saldo_inicial, self)
        else:
            nova_conta = Conta_Poupança(numero, saldo_inicial, self)

        cliente.adicionar_conta(nova_conta)
        return nova_conta

    def excluir_cliente(self, cpf):
        '''Remove o cliente e todas as contas dele. Devolve True se excluiu.'''
        cliente = self.buscar_cliente(cpf_com_pontinhos(cpf))
        if cliente is None:
            return False
        
        self.clientes.remove(cliente)
        self.agencia_do_cliente.pop(cliente, None)
        return True
    

    
    #Seção: Buscas / Consulta



    def buscar_cliente(self, cpf):
        '''Devolve o Cliente com esse cpf, ou None.'''
        cpf_formatado = cpf_com_pontinhos(cpf)
        for cliente in self.clientes:
            if cliente.cpf == cpf_formatado:
                return cliente
        return None

    def buscar_conta(self, numero):
        '''Devolve a Conta com esse número, ou None.'''
        for conta in self.todas_as_contas():
            if conta.numero == numero:
                return conta
        return None




    #Seção: Listagem 



    #listagem de clientes e contas automatica no html (etapa anterior)
    '''mantemos esses métodos das etapas anteriores'''

    '''novo método'''
    #obs: não pode ser get_contas por causa do metodo do Cliente
    def todas_as_contas(self):
        '''Retorna uma lista c/ todas as contas de todas as agencias.'''
        #Agencia não guarda mais as contas, quem guarda é cada Cliente
        contas = []
        for cliente in self.clientes:
            for conta in cliente.get_contas():
                contas.append(conta)
        return contas

    #novo método do diagrama de classes (etapa 5): get_clientes
    # mudando o nome só pra ficar mais fácil de entender
    def todos_os_clientes(self):
        '''Retorna uma lista c/ todos os clientes de todas as agencias.'''
        return self.clientes

    def todas_as_agencias(self): #etapa 4, mas refatorado para a etapa final
        '''Retorna uma lista c/ todas as agencias.'''
        num_agencias = []
        for numero in self.agencias: 
            num_agencias.append(numero["numero"])
        return num_agencias 

    '''def todas_as_transacoes(self): #capricho da etapa 6
        pass'''



    '''observação importante para essa sessão: as funções ~antigas~ voltam como objetos da classe Agencia para deixar a classe
    com mais controle com os dados, não só depender do html'''
          
    










'''ATUALIZADO para a etapa final: agencias Dawn Bank!'''
agencia_dawn_bank = Agencia()

'''POSSÍVEL MELHORIA: ROTAS NO MAIN OU EM UM ARQ ROUTES'''
#reason: se nao muda atributos, não é necessário na classe

#Seção: HTML !
#Rotas (cada uma só recebe o pedido, chama a Agencia e responde)

#ROTA (HTML): recebe o pedido, chama o método excluir_cliente e responde
@agencia.route("/excluir_cliente", methods=["POST"])
def excluir_cliente():
    # dados do cliente
    cpf = request.form.get("cpf")

    # verifica se o cliente existe e já exclui
    if agencia_dawn_bank.excluir_cliente(cpf):
        agencia_dawn_bank.salvar_json() # adicionado
        flash(f"Cliente (CPF: {cpf}) foi excluído com sucesso!", "success")
    else:
        flash("Cliente não encontrado para exclusão.", "danger")

    return redirect(url_for("relatorios_gerais"))

#Seção: Buscas / Consulta

#ROTA (HTML): recebe o pedido, chama o método buscar_cliente e responde
@agencia.route("/buscar_cpf", methods=["POST"])
def buscar_por_cpf():
    consultar_cpf = cpf_com_pontinhos(request.form.get("cpf"))
    cliente = agencia_dawn_bank.buscar_cliente(consultar_cpf)

    if cliente is not None:
        flash(f"CPF encontrado! Dados: {cliente.to_dict()}", "success")
    else:
        flash("CPF não encontrado na lista de clientes!", "danger")

    return redirect(url_for("relatorios_gerais"))


#ROTA (HTML): recebe o pedido, chama o método buscar_conta e responde
@agencia.route("/buscar_conta", methods=["POST"])
def buscar_por_conta():
    consultar_conta = request.form.get("numero")
    conta = agencia_dawn_bank.buscar_conta(consultar_conta)

    if conta is not None:
        flash(f"Conta encontrada! Dados: {conta.to_dict()}", "success")
    else:
        flash("Conta não encontrada na lista de contas!", "danger")

    return redirect(url_for("relatorios_gerais"))


'''COLOCAR ESSA ROTA EM RELATORIOS
#ROTA (HTML): pega os dados da Agencia e manda para o relatorios.html
@agencia.route("/relatorios")
def relatorios():
    
    if "cliente_logado" not in session:
        flash("Faça login para acessar o sistema.", "warning")
        return redirect(url_for("index"))

    
    cpf_gerente = cpf_com_pontinhos("000.000.000-00") 

    if session.get("cliente_logado") != cpf_gerente:
        flash("Acesso negado! Esta área é exclusiva para administradores.", "danger")
        return redirect(url_for("index"))
    
    resultado = agencia_dawn_bank.maior_menor_saldo()
    if resultado is None: #sem contas
        maior, menor = None, None
    else:
        maior, menor = resultado

    return render_template(
        "relatorios.html",
        total_clientes=agencia_dawn_bank.numero_de_clientes(),
        total_contas=agencia_dawn_bank.numero_de_contas(),
        total_saldos=agencia_dawn_bank.saldo_total(),
        media_saldos=agencia_dawn_bank.saldo_medio(),
        contas=agencia_dawn_bank.todas_as_contas(),
        clientes=agencia_dawn_bank.get_clientes(),
        agencias=agencia_dawn_bank.lista_de_agencias(),
        maior_saldo=maior,
        menor_saldo=menor
    )'''
