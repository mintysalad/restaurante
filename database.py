
import sqlite3

BANCO = "restaurante.db"


def conectar():
    con = sqlite3.connect(BANCO)
    con.row_factory = sqlite3.Row
    return con


def criar_tabelas():
    con = conectar()

    con.execute("""
        CREATE TABLE IF NOT EXISTS cardapio (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            categoria TEXT NOT NULL,
            descricao TEXT NOT NULL,
            preco REAL NOT NULL,
            imagem_url TEXT,
            disponivel INTEGER DEFAULT 1
        )
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente TEXT NOT NULL,
            mesa TEXT NOT NULL,
            prato_id INTEGER NOT NULL,
            quantidade INTEGER NOT NULL,
            observacao TEXT,
            status TEXT DEFAULT 'Em preparo',
            FOREIGN KEY (prato_id) REFERENCES cardapio(id)
        )
    """)

    con.commit()
    con.close()


def popular_iniciais():
    con = conectar()

    total = con.execute(
        "SELECT COUNT(*) FROM cardapio"
    ).fetchone()[0]

    if total == 0:
        iniciais = [
            (
                "Pizza Margherita", "Pizzas",
                "Molho de tomate, muçarela, manjericão e azeite.",
                55.00, "https://www.instagram.com/toletole_meimei/", 1
            ),
            (
                "Pizza Quattro Stagioni", "Pizzas",
                "Dividida em quatro partes (azeitona, presunto, alcachofra e cogumelo).",
                70.00, "https://www.instagram.com/toletole_meimei/", 1
            ),
            (
                "Pizza Quattro Formaggi", "Pizzas",
                "Quatro queijos (muçarela, gorgonzola, parmesão e fontina).",
                65.00, "https://www.instagram.com/toletole_meimei/", 1
            ),
            (
                "Pizza Boscaiola", "Pizzas",
                "Cogumelo, linguiça e muçarela.",
                50.00, "https://www.instagram.com/toletole_meimei/", 1
            ),
            (
                "Gelato", "Sobremesas",
                "Limone, Cioccolato, Nocciola e Gianduia, Pistacchio.",
                30.00, "https://www.instagram.com/toletole_meimei/", 1
            ),
            (
                "Tiramisù", "Sobremesas",
                "Camadas de biscoitos embebidos em café e creme de mascarpone, finalizado com cacau em pó.",
                35.00, "https://www.instagram.com/toletole_meimei/", 1
            ),
            (
                "Aperol Spritz", "Bebidas",
                "Drink italiano à base de Aperol, espumante e água com gás.",
                25.00, "https://www.instagram.com/toletole_meimei/", 1
            ),
            (
                "Vinho Verdicchio", "Bebidas",
                "Vinho branco italiano.",
                200.00, "https://www.instagram.com/toletole_meimei/", 1
            ),
            (
                "Espumante Lambrusco", "Bebidas",
                "Espumante italiano.",
                85.00, "https://www.instagram.com/toletole_meimei/", 1
            ),
            (
                "Limonada", "Bebidas",
                "Limonada natural.",
                15.00, "https://www.instagram.com/toletole_meimei/", 1
            ),
            (
                "Soda Italiana", "Bebidas",
                "Sabores: limão, framboesa e lichia.",
                25.00, "https://www.instagram.com/toletole_meimei/", 1
            ),
        ]

        con.executemany("""
            INSERT INTO cardapio
            (nome, categoria, descricao, preco, imagem_url, disponivel)
            VALUES (?, ?, ?, ?, ?, ?)
        """, iniciais)

        con.commit()

    con.close()


# --- CRUD CARDÁPIO ---

def listar_cardapio(categoria=None, termo=None):
    con = conectar()

    if categoria:
        dados = con.execute(
            """
            SELECT * FROM cardapio
            WHERE categoria = ?
            ORDER BY disponivel DESC, nome ASC
            """,
            (categoria,)
        ).fetchall()

    elif termo:
        dados = con.execute(
            """
            SELECT * FROM cardapio
            WHERE nome LIKE ? OR descricao LIKE ? OR categoria LIKE ?
            ORDER BY disponivel DESC, nome ASC
            """,
            (f"%{termo}%", f"%{termo}%", f"%{termo}%")
        ).fetchall()

    else:
        dados = con.execute("""
            SELECT * FROM cardapio
            ORDER BY disponivel DESC, categoria ASC, nome ASC
        """).fetchall()

    con.close()
    return dados


def buscar_prato_id(id):
    con = conectar()

    dado = con.execute(
        "SELECT * FROM cardapio WHERE id = ?",
        (id,)
    ).fetchone()

    con.close()
    return dado


def inserir_prato(nome, categoria, descricao, preco, imagem_url):
    con = conectar()

    con.execute(
        """
        INSERT INTO cardapio
        (nome, categoria, descricao, preco, imagem_url)
        VALUES (?, ?, ?, ?, ?)
        """,
        (nome, categoria, descricao, preco, imagem_url)
    )

    con.commit()
    con.close()


def atualizar_prato(id, nome, categoria, descricao, preco, imagem_url, disponivel):
    con = conectar()

    con.execute(
        """
        UPDATE cardapio
        SET nome = ?, categoria = ?, descricao = ?,
            preco = ?, imagem_url = ?, disponivel = ?
        WHERE id = ?
        """,
        (nome, categoria, descricao, preco, imagem_url, disponivel, id)
    )

    con.commit()
    con.close()


def excluir_prato(id):
    con = conectar()

    con.execute(
        "DELETE FROM cardapio WHERE id = ?",
        (id,)
    )

    con.commit()
    con.close()


# --- PEDIDOS / COZINHA ---

def inserir_pedido(cliente, mesa, prato_id, quantidade, observacao):
    con = conectar()

    con.execute(
        """
        INSERT INTO pedidos
        (cliente, mesa, prato_id, quantidade, observacao)
        VALUES (?, ?, ?, ?, ?)
        """,
        (cliente, mesa, prato_id, quantidade, observacao)
    )

    con.commit()
    con.close()


def listar_pedidos():
    con = conectar()

    dados = con.execute("""
        SELECT
            p.id,
            p.cliente,
            p.mesa,
            p.quantidade,
            p.observacao,
            p.status,
            c.nome AS prato_nome,
            c.preco AS prato_preco
        FROM pedidos p
        JOIN cardapio c ON p.prato_id = c.id
        ORDER BY p.status ASC, p.id DESC
    """).fetchall()

    con.close()
    return dados


def concluir_pedido(id):
    con = conectar()

    con.execute(
        "UPDATE pedidos SET status = 'Pronto' WHERE id = ?",
        (id,)
    )

    con.commit()
    con.close()


# --- INICIALIZAÇÃO DO BANCO ---

criar_tabelas()
popular_iniciais()
