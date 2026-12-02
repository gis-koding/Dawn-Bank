from flask import Flask, render_template, request, redirect, url_for, flash, session
from biblioteca import cpf_com_pontinhos, decimal_ao_jeito_brasileiro
from agencia import agencia, agencia_unica
from cliente import Cliente

#agora o main só precisa do agencia unica
app = Flask(__name__)
app.secret_key = "chavinho"  # para gerenciar sessões e mensagens flash/print
app.register_blueprint(agencia)
#app.register_blueprint(op); não vamos mais usar
agencia_unica.carregar_json()


@app.route("/")
def index():
    cpf = session.get("cliente_logado")
    cliente = agencia_unica.buscar_cliente(cpf) if cpf else None

    contas = cliente.get_contas() if cliente else []

    return render_template(
        "index.html",
        cliente=cliente,
        contas=contas
    )


@app.route("/entrar", methods=["POST"])
def Entrar():
    cpf = cpf_com_pontinhos(request.form.get("cpf"))
    cliente = agencia_unica.buscar_cliente(cpf)

    if cliente is None:
        flash("Cliente não encontrado!", "danger")
    else:
        session["cliente_logado"] = cliente.cpf
        flash("Login realizado com sucesso!", "success")

    return redirect(url_for("index"))


@app.route("/registrar", methods=["POST"])
def Registrar():
    nome = request.form.get("nome")
    cpf = cpf_com_pontinhos(request.form.get("cpf"))
    tipo = request.form.get("tipo")

    # Verifica se o CPF já existe
    if agencia_unica.buscar_cliente(cpf):
        flash("Cliente já cadastrado.", "danger")
        return redirect(url_for("index"))

    # Cria o cliente com os atributos atuais
    novo_cliente = Cliente(nome, cpf, "", "")

    agencia_unica.adicionar_cliente(novo_cliente)

    conta = agencia_unica.abrir_conta(novo_cliente, tipo)

    if conta:
        agencia_unica.salvar_json()
        session["cliente_logado"] = novo_cliente.cpf
        flash("Cadastro realizado com sucesso!", "success")
    else:
        agencia_unica.excluir_cliente(cpf)
        flash("Não foi possível abrir a conta.", "danger")

    return redirect(url_for("index"))


@app.route("/sair")
def Sair():
    session.pop("cliente_logado", None)
    flash("Você saiu da conta.", "info")
    return redirect(url_for("index"))


# Localiza uma conta pertencente ao cliente logado
def obter_conta_cliente():
    cpf = session.get("cliente_logado")

    if not cpf:
        return None

    cliente = agencia_unica.buscar_cliente(cpf)

    if cliente is None:
        return None

    numero = request.form.get("numero_conta")

    for conta in cliente.get_contas():
        if conta.numero == numero:
            return conta

    return None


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
        agencia_unica.salvar_json()

    return redirect(url_for("index"))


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
        agencia_unica.salvar_json()

    return redirect(url_for("index"))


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

    cliente_destino = agencia_unica.buscar_cliente(cpf_destino)

    if cliente_destino is None or not cliente_destino.contas:
        flash("Cliente de destino não encontrado.", "danger")
    else:
        numero_destino = request.form.get("conta_destino")

        conta_destino = next(
            (
                conta for conta in cliente_destino.contas
                if conta.numero == numero_destino
            ),
            None
        )

        if conta_destino is None:
            flash("Conta de destino não encontrada.", "danger")
        else:
            conta_origem.pix(valor, conta_destino)
            agencia_unica.salvar_json()

    return redirect(url_for("index"))


if __name__ == '__main__':
    print("Servidor iniciado em http://127.0.0.1:5000")
    app.run(debug=True)