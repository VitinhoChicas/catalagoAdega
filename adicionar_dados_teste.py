# =============================================================================
# SCRIPT PARA ADICIONAR DADOS DE TESTE
# =============================================================================
# Execute este arquivo para popular o banco com categorias e produtos de exemplo
# Comando: python adicionar_dados_teste.py
#
# IMPORTANTE: Pare o servidor (Ctrl+C) antes de executar este script!
# =============================================================================

from database import Database

def adicionar_dados():
    """
    Adiciona categorias e produtos de exemplo no banco.
    Usa imagens reais do Unsplash (gratuitas e funcionais).
    """
    print("Conectando ao banco...")
    db = Database()

    print("\n📁 Adicionando categorias...")

    # ==========================================================================
    # CATEGORIAS DE EXEMPLO
    # Imagens do Unsplash (gratuitas, alta qualidade)
    # ==========================================================================
    categorias = [
        ("Lanches", "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=400"),
        ("Bebidas", "https://images.unsplash.com/photo-1544145945-f90425340c7e?w=400"),
        ("Sobremesas", "https://images.unsplash.com/photo-1551024601-bec78aea704b?w=400"),
        ("Porções", "https://images.unsplash.com/photo-1630384060421-cb20d0e0649d?w=400"),
    ]

    ids_categorias = {}
    for nome, imagem in categorias:
        id_cat = db.adicionar_categoria(nome, imagem)
        ids_categorias[nome] = id_cat
        print(f"   ✅ {nome} (ID: {id_cat})")

    print("\n🍔 Adicionando produtos...")

    # ==========================================================================
    # PRODUTOS DE EXEMPLO
    # Formato: (nome, descrição, preço, categoria, imagem_url, destaque, promo)
    # ==========================================================================
    produtos = [
        # ==================== LANCHES ====================
        {
            "nome": "X-Burguer",
            "descricao": "Pão, hambúrguer artesanal, queijo, alface e tomate",
            "preco": 18.90,
            "categoria": "Lanches",
            "imagem": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=400",
            "destaque": True,
            "preco_promo": None
        },
        {
            "nome": "X-Bacon",
            "descricao": "Pão, hambúrguer, queijo, bacon crocante e molho especial",
            "preco": 22.90,
            "categoria": "Lanches",
            "imagem": "https://images.unsplash.com/photo-1553979459-d2229ba7433b?w=400",
            "destaque": False,
            "preco_promo": None
        },
        {
            "nome": "X-Tudo",
            "descricao": "Pão, hambúrguer, queijo, bacon, ovo, presunto e salada",
            "preco": 32.90,
            "categoria": "Lanches",
            "imagem": "https://images.unsplash.com/photo-1572802419224-296b0aeee0d9?w=400",
            "destaque": True,
            "preco_promo": 28.90
        },
        {
            "nome": "Hot Dog Especial",
            "descricao": "Pão de hot dog, duas salsichas, molhos, batata palha",
            "preco": 15.90,
            "categoria": "Lanches",
            "imagem": "https://images.unsplash.com/photo-1612392062631-94f75739a237?w=400",
            "destaque": False,
            "preco_promo": None
        },

        # ==================== BEBIDAS ====================
        {
            "nome": "Coca-Cola 350ml",
            "descricao": "Refrigerante gelado - lata",
            "preco": 6.00,
            "categoria": "Bebidas",
            "imagem": "https://images.unsplash.com/photo-1629203851122-3726ecdf080e?w=400",
            "destaque": False,
            "preco_promo": None
        },
        {
            "nome": "Suco Natural",
            "descricao": "Laranja, limão, maracujá ou abacaxi - 300ml",
            "preco": 9.90,
            "categoria": "Bebidas",
            "imagem": "https://images.unsplash.com/photo-1621506289937-a8e4df240d0b?w=400",
            "destaque": True,
            "preco_promo": None
        },
        {
            "nome": "Milkshake",
            "descricao": "Chocolate, morango ou baunilha - 400ml",
            "preco": 16.90,
            "categoria": "Bebidas",
            "imagem": "https://images.unsplash.com/photo-1572490122747-3968b75cc699?w=400",
            "destaque": False,
            "preco_promo": 14.90
        },
        {
            "nome": "Água Mineral",
            "descricao": "Com ou sem gás - 500ml",
            "preco": 4.00,
            "categoria": "Bebidas",
            "imagem": "https://images.unsplash.com/photo-1548839140-29a749e1cf4d?w=400",
            "destaque": False,
            "preco_promo": None
        },

        # ==================== SOBREMESAS ====================
        {
            "nome": "Pudim",
            "descricao": "Pudim de leite condensado caseiro",
            "preco": 10.90,
            "categoria": "Sobremesas",
            "imagem": "https://images.unsplash.com/photo-1624353365286-3f8d62daad51?w=400",
            "destaque": False,
            "preco_promo": None
        },
        {
            "nome": "Brownie com Sorvete",
            "descricao": "Brownie de chocolate com sorvete de creme e calda",
            "preco": 18.90,
            "categoria": "Sobremesas",
            "imagem": "https://images.unsplash.com/photo-1564355808539-22fda35bed7e?w=400",
            "destaque": True,
            "preco_promo": None
        },
        {
            "nome": "Sorvete",
            "descricao": "3 bolas - escolha seus sabores favoritos",
            "preco": 14.90,
            "categoria": "Sobremesas",
            "imagem": "https://images.unsplash.com/photo-1497034825429-c343d7c6a68f?w=400",
            "destaque": False,
            "preco_promo": 12.90
        },

        # ==================== PORÇÕES ====================
        {
            "nome": "Batata Frita",
            "descricao": "Porção generosa de batata frita crocante",
            "preco": 22.90,
            "categoria": "Porções",
            "imagem": "https://images.unsplash.com/photo-1630384060421-cb20d0e0649d?w=400",
            "destaque": True,
            "preco_promo": None
        },
        {
            "nome": "Onion Rings",
            "descricao": "Anéis de cebola empanados e crocantes",
            "preco": 24.90,
            "categoria": "Porções",
            "imagem": "https://images.unsplash.com/photo-1639024471283-03518883512d?w=400",
            "destaque": False,
            "preco_promo": None
        },
        {
            "nome": "Nuggets",
            "descricao": "12 unidades de frango empanado com molho",
            "preco": 26.90,
            "categoria": "Porções",
            "imagem": "https://images.unsplash.com/photo-1562967914-608f82629710?w=400",
            "destaque": False,
            "preco_promo": 22.90
        },
    ]

    for p in produtos:
        categoria_id = ids_categorias[p["categoria"]]
        db.adicionar_produto_completo(
            nome=p["nome"],
            preco=p["preco"],
            categoria_id=categoria_id,
            descricao=p["descricao"],
            imagem_url=p["imagem"],
            destaque=p["destaque"],
            preco_promocional=p["preco_promo"]
        )
        promo_txt = f" (PROMO: R$ {p['preco_promo']:.2f})" if p["preco_promo"] else ""
        print(f"   ✅ {p['nome']} - R$ {p['preco']:.2f}{promo_txt}")

    # ==========================================================================
    # ADICIONAIS DE EXEMPLO
    # ==========================================================================
    print("\n🧊 Adicionando adicionais...")

    adicionais = [
        ("Bacon Extra", 4.00),
        ("Queijo Extra", 3.00),
        ("Ovo", 2.50),
        ("Gelo", 0.00),
        ("Canudo", 0.00),
        ("Chantilly", 3.00),
        ("Calda de Chocolate", 2.00),
    ]

    for nome, preco in adicionais:
        db.adicionar_adicional(nome, preco)
        if preco > 0:
            print(f"   ✅ {nome} - +R$ {preco:.2f}")
        else:
            print(f"   ✅ {nome} - Grátis")

    print("\n" + "="*50)
    print("✅ DADOS DE TESTE ADICIONADOS COM SUCESSO!")
    print("="*50)
    print("\nAgora execute o servidor:")
    print("   python main.py")
    print("\nE acesse: http://localhost:8000")


if __name__ == "__main__":
    adicionar_dados()
