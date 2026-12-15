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

@app.route("/cadastro", methods="GET", "POST")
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