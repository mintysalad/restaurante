from flask import Flask, render_template, request, redirect, url_for, flash
import database as db

app = Flask(__name__)
app.secret_key = "restaurante_grano_douro_key"

@app.route("/")
def index():
    categoria = request.args.get("categoria", "").strip()
    termo = request.args.get("q", "").strip()

    pratos = db.listar_cardapio(categoria=categoria or None, termo=termo or None)
    return render_template("index.html", pratos=pratos, categoria_ativa=categoria, termo=termo)

@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        nome = request.form["nome"].strip()
        categoria = request.form["categoria"].strip()
        descricao = request.form["descricao"].strip()
        preco = float(request.form["preco"])
        imagem_url = request.form["imagem_url"].strip()

        if nome and descricao:
            db.inserir_prato(nome, categoria, descricao, preco, imagem_url)
            flash(f"Prato '{nome} adicionado ao cardápio!", "sucesso")
            return redirect(url_for("index"))
    
    return render_template("cadastro.html")

@app.route("/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    prato = db.buscar_prato_id(id)
    if not prato:
        flash("Prato não encontrado.", "erro")
        return redirect(url_for("index"))
    
    if request.method == "POST":
        nome = request.form["nome"].strip()
        categoria = request.form["categoria"].strip()
        descricao = request.form["descricao"].strip()
        preco = float(request.form["preco"])
        imagem_url = request.form["imagem_url"].strip()
        disponivel = 1 if "disponivel" in request.form else 0

        db.atualizar_prato(id, nome, categoria, descricao, preco, imagem_url, disponivel)
        flash("Prato atualizado com sucesso!", "sucesso")
        return redirect(url_for("index"))
    
    return render_template("editar.html", prato=prato)

@app.route("/excluir/<int:id>")
def excluir(id):
    prato = db.buscar_prato_id(id)
    if prato:
        db.excluir_prato(id)
        flash(f"'{prato['nome']}' foi removido do cardápio.", "sucesso")
    return redirect(url_for("index"))

@app.route("/pedidos", methods=["GET", "POST"])
def pedidos():
    if request.method == "POST":
        cliente = request.form["cliente"].strip
        mesa = request.form["mesa"].strip
        observacao = request.form["observacao"].strip

        # Recebe as listas de pratos e quantidades enviadas
        pratos_ids = request.form.getlist("prato_id[]")
        quantidades = request.form.getlist("quantidade[]")

        if cliente and mesa and pratos_ids:
            for p_id, qtd in zip(pratos_ids, quantidades):
                db.inserir_pedido(cliente, mesa, int(p_id), int(qtd), observacao)

            flash(f"Pedido com {len(pratos_ids)} item(ns) enviado para a cozinha!", "sucesso")
            return redirect(url_for("pedidos"))
        
    pratos_disponiveis = [p for p in db.listar_cardapio() if p["disponivel" == 1]]
    lista_pedidos = db.listar_pedidos()
    prato_selecionado = request.args.get("prato_id", type=int)

    return render_template(
        "pedidos.html",
        pratos=pratos_disponiveis,
        pedidos=lista_pedidos,
        prato_selecionado=prato_selecionado
    )
@app.route("/pedidos/concluir/<int:id>")
def concluir_pedido(id):
    db.concluir_pedido(id)
    flash("Pedido marcado como Pronto", "sucesso")
    return redirect(url_for("pedidos"))

if __name__ == "__main__":
    app.run(debug=True)