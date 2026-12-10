from flask import Flask, render_template, request, redirect, url_for, flash, session, make_response, request, abort
from biblioteca import cpf_com_pontinhos, decimal_ao_jeito_brasileiro
from agencia import agencia_dawn_bank, agencia
from cliente import Cliente
from relatorios import Relatorios
import conta
from regressaolinear import regressao_linear #etapa6 - extra :)

#agora o main só precisa do agencia unica
app = Flask(__name__)
app.secret_key = "chavinho"  # para gerenciar sessões e mensagens flash/print
app.register_blueprint(agencia)
#app.register_blueprint(op); não vamos mais usar
agencia_dawn_bank.carregar_json()
agencia_dawn_bank.criar_gerente()
agencia_dawn_bank.salvar_json()


# ==========================================
# PÁGINA INICIAL
# ==========================================

@app.route("/")
def index():

    cpf = session.get("cliente_logado")

    cliente = agencia_dawn_bank.buscar_cliente(cpf) if cpf else None

    contas = cliente.get_contas() if cliente else []

    return render_template(
        "index.html",
        cliente=cliente,
        contas=contas
    )


# ==========================================
# LOGIN
# ==========================================

@app.route("/entrar", methods=["POST"])
def Entrar():

    cpf = cpf_com_pontinhos(request.form.get("cpf"))

    senha = request.form.get("senha")  #pedindo senha
    cpf_gerente = cpf_com_pontinhos("000.000.000-00")
    if cpf == cpf_gerente and senha != "gerente":
        flash("Acesso negado! Somente gerente!", "danger")
        return redirect(url_for("index"))

    cliente = agencia_dawn_bank.buscar_cliente(cpf)

    if cliente is None:
        flash("Cliente não encontrado!", "danger")
    else:
        session["cliente_logado"] = cliente.cpf
        flash("Login realizado com sucesso!", "success")

    return redirect(url_for("index"))


# ==========================================
# CADASTRO
# ==========================================

@app.route("/registrar", methods=["POST"])
def Registrar():

    nome = request.form.get("nome")
    cpf = cpf_com_pontinhos(request.form.get("cpf"))
    telefone = request.form.get("telefone")
    email = request.form.get("email")
    tipo = request.form.get("tipo")

    if agencia_dawn_bank.buscar_cliente(cpf):
        flash("Cliente já cadastrado.", "danger")
        return redirect(url_for("index"))

    novo_cliente = Cliente(nome, cpf, telefone, email)

    agencia_dawn_bank.adicionar_cliente(novo_cliente)

    conta = agencia_dawn_bank.abrir_conta(novo_cliente, tipo, saldo_inicial=0.13)

    if conta:
        agencia_dawn_bank.salvar_json()
        session["cliente_logado"] = novo_cliente.cpf
        flash("Cadastro realizado com sucesso!", "success")

    else:
        agencia_dawn_bank.excluir_cliente(cpf)
        flash("Não foi possível abrir a conta.", "danger")

    return redirect(url_for("index"))


# ==========================================
# SAIR
# ==========================================

@app.route("/sair")
def Sair():

    session.pop("cliente_logado", None)

    flash("Você saiu da conta.", "info")

    return redirect(url_for("index"))


# ==========================================
# LOCALIZAR CONTA DO CLIENTE LOGADO
# ==========================================

def obter_conta_cliente():

    cpf = session.get("cliente_logado")

    if not cpf:
        return None

    cliente = agencia_dawn_bank.buscar_cliente(cpf)

    if cliente is None:
        return None

    numero = request.form.get("numero_conta")

    for conta in cliente.get_contas():

        if conta.numero == numero:
            return conta

    return None


# ==========================================
# DEPÓSITO
# ==========================================

@app.route("/deposito", methods=["POST"])
def Deposito():

    conta = obter_conta_cliente()

    if conta is None:
        flash("Conta não encontrada ou não pertence ao cliente.", "danger")

    else:

        valor = decimal_ao_jeito_brasileiro(
            request.form.get("valor")
        )

        conta.deposito(valor)

        agencia_dawn_bank.salvar_json()

    return redirect(url_for("index"))


# ==========================================
# SAQUE
# ==========================================

@app.route("/saque", methods=["POST"])
def Saque():

    conta = obter_conta_cliente()

    if conta is None:
        flash("Conta não encontrada ou não pertence ao cliente.", "danger")

    else:

        valor = decimal_ao_jeito_brasileiro(
            request.form.get("valor")
        )

        conta.saque(valor)

        agencia_dawn_bank.salvar_json()

    return redirect(url_for("index"))


# ==========================================
# PIX
# ==========================================

@app.route("/pix", methods=["POST"])
def Pix():

    conta_origem = obter_conta_cliente()

    if conta_origem is None:
        flash("Conta de origem não encontrada.", "danger")
        return redirect(url_for("index"))

    valor = decimal_ao_jeito_brasileiro(
        request.form.get("valor")
    )

    cpf_destino = cpf_com_pontinhos(
        request.form.get("destino")
    )

    cliente_destino = agencia_dawn_bank.buscar_cliente(cpf_destino)

    if cliente_destino is None or not cliente_destino.get_contas():

        flash("Cliente de destino não encontrado.", "danger")

    else:

        numero_destino = request.form.get("conta_destino")

        conta_destino = next((conta for conta in cliente_destino.get_contas() if conta.numero == numero_destino),None)

        if conta_destino is None:
            flash("Conta de destino não encontrada.", "danger")

        else:
            conta_origem.pix(valor, conta_destino)
            agencia_dawn_bank.salvar_json()

    return redirect(url_for("index"))


# ==========================================
# EXTRATO
# ==========================================

@app.route("/extrato", methods=["POST"])
def Extrato():

    conta = obter_conta_cliente()

    if conta is None:
        flash("Conta não encontrada.", "danger")
        return redirect(url_for("index"))

    if not hasattr(conta, "emitir_extrato"):
        flash("Esta funcionalidade está disponível apenas para conta corrente.", "warning")
        return redirect(url_for("index"))

    extrato = conta.emitir_extrato()

    tendencia_da_conta = regressao_linear(conta) #etapa6 - extra :)

    return render_template(
        "extrato.html",
        extrato=extrato,
        regressao_linear = tendencia_da_conta #etapa6 - extra :)
    )


# ==========================================
# PROJEÇÃO DE RENDIMENTO
# ==========================================

@app.route("/projecao", methods=["POST"])
def Projecao():

    conta = obter_conta_cliente()

    if conta is None:
        flash("Conta não encontrada.", "danger")
        return redirect(url_for("index"))

    if not hasattr(conta, "consultar_projecao_rendimento"):
        flash("A projeção está disponível apenas para conta poupança.", "warning")
        return redirect(url_for("index"))

    try:
        meses = int(request.form.get("meses"))

        if meses <= 0:
            raise ValueError

    except (ValueError, TypeError):
        flash("Informe uma quantidade válida de meses.", "danger")
        return redirect(url_for("index"))

    saldo_atual = conta.saldo

    saldo_projetado = conta.consultar_projecao_rendimento(meses)

    rendimento = saldo_projetado - saldo_atual

    return render_template(
        "projecao.html",
        conta=conta,
        meses=meses,
        saldo_atual=saldo_atual,
        saldo_projetado=saldo_projetado,
        rendimento=rendimento
    )

# ==========================================
# RELATORIOS CLIENTE E GERAIS
# ==========================================

'''Rota individual -> cliente
Rota geral -> gerente'''
#** da liberdade ao html abrir os dicts'''

@app.route("/investimentos")
def investimentos():

    cpf = session.get("cliente_logado")

    if not cpf:
        return redirect(url_for("index"))

    cliente = agencia_dawn_bank.buscar_cliente(cpf)

    if not cliente:
        return redirect(url_for("index"))

    relatorio = Relatorios(agencia_dawn_bank)

    graficos = {
            "distribuicao": relatorio.plot_distribuicao_contas(cliente),
            "movimentacao": relatorio.plot_movimentacao_mensal(cliente),
            "evolucao": relatorio.plot_evolucao_temporal(cliente)
            }

    return render_template("relatorios_cliente.html", cliente=cliente, **graficos)

@app.route("/relatorios-gerais")
def relatorios_gerais():

    if "cliente_logado" not in session:
        flash("Faça login para acessar o sistema.", "warning")
        return redirect(url_for("index"))
    
    cpf_gerente = cpf_com_pontinhos("000.000.000-00") 
    
    if session.get("cliente_logado") != cpf_gerente:
        flash("Acesso negado! Esta área é exclusiva para administradores.", "danger")
        return redirect(url_for("index"))

    relatorio = Relatorios(agencia_dawn_bank)
    dados = relatorio.to_dict()
    
    return render_template("relatorios_gerais.html", **dados)


# ==========================================
# TEMAS E CSS
# ==========================================


TEMAS = {
    "entardecer": "Entardecer",
    "horizonte": "Horizonte",
    "mare": "Maré",
    "crepusculo": "Crepúsculo",
}

@app.context_processor
def injetar_tema():
    tema = request.cookies.get("tema")
    if tema not in TEMAS:
        tema = "entardecer"
    return {"tema": tema, "temas": TEMAS}

@app.route("/tema/<nome>")
def mudar_tema(nome):
    if nome not in TEMAS:
        abort(404)
    resposta = make_response(redirect(request.referrer or url_for("index")))
    resposta.set_cookie("tema", nome, max_age=60 * 60 * 24 * 365, samesite="Lax")
    return resposta


# ==========================================
# 'MAIN'
# ==========================================

if __name__ == '__main__':
    print("Servidor iniciado em http://127.0.0.1:5000")
    app.run(debug=True)