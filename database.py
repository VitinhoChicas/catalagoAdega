# =============================================================================
# CATÁLOGO WEB - CONEXÃO COM BANCO DE DADOS
# =============================================================================
# Este arquivo gerencia toda a comunicação com o MySQL:
# 1. Conecta ao banco de dados
# 2. Cria as tabelas automaticamente
# 3. Fornece métodos para buscar e inserir dados
# =============================================================================

# -----------------------------------------------------------------------------
# IMPORTAÇÕES
# -----------------------------------------------------------------------------
# os: para ler variáveis de ambiente (configurações do sistema)
import os

# dotenv: carrega variáveis do arquivo .env
from dotenv import load_dotenv

# Carrega o arquivo .env (se existir)
load_dotenv()

# mysql.connector: biblioteca oficial do MySQL para Python
import mysql.connector

# pooling: gerencia um "pool" (conjunto) de conexões reutilizáveis
from mysql.connector import pooling

# Optional: tipo para indicar que pode retornar None
from typing import Optional


# =============================================================================
# CONFIGURAÇÃO DO BANCO DE DADOS
# =============================================================================
# As configurações vêm de variáveis de ambiente
# No Railway, essas variáveis são definidas automaticamente
# Para desenvolvimento local, usamos valores padrão

DB_CONFIG = {
    # Host: endereço do servidor MySQL
    # Railway define MYSQL_HOST automaticamente
    # Local: usa "localhost"
    "host": os.getenv("MYSQL_HOST", "localhost"),

    # Porta: porta do MySQL (padrão é 3306)
    "port": int(os.getenv("MYSQL_PORT", 3306)),

    # Usuário: nome de usuário do MySQL
    "user": os.getenv("MYSQL_USER", "root"),

    # Senha: senha do MySQL
    "password": os.getenv("MYSQL_PASSWORD", ""),

    # Database: nome do banco de dados
    "database": os.getenv("MYSQL_DATABASE", "catalogo"),

    # Charset: codificação de caracteres (utf8mb4 suporta emojis)
    "charset": "utf8mb4",

    # Collation: regras de comparação de texto
    "collation": "utf8mb4_unicode_ci"
}


# =============================================================================
# CLASSE DATABASE
# =============================================================================
# Esta classe encapsula toda a lógica de banco de dados
# Usa "connection pooling" para reutilizar conexões e melhorar performance

class Database:
    """
    Gerencia conexões com o MySQL usando connection pooling.

    O que é connection pooling?
    - Em vez de criar uma nova conexão a cada requisição (lento)
    - Mantemos um "pool" (conjunto) de conexões prontas para uso
    - Quando precisamos, pegamos uma do pool, usamos e devolvemos
    - Isso é MUITO mais rápido para sites com muitos acessos
    """

    # -------------------------------------------------------------------------
    # INICIALIZAÇÃO
    # -------------------------------------------------------------------------

    def __init__(self):
        """
        Inicializa o pool de conexões com o MySQL.
        Executado quando o servidor inicia.
        """
        try:
            # Cria o pool de conexões
            self.pool = pooling.MySQLConnectionPool(
                pool_name="catalogo_pool",  # Nome do pool (identificador)
                pool_size=5,                 # Máximo de 5 conexões simultâneas
                pool_reset_session=True,     # Reseta a sessão ao devolver
                **DB_CONFIG                  # Passa as configurações do banco
            )
            print("✅ Conexão com banco estabelecida!")

            # Cria as tabelas se não existirem
            self._criar_tabelas()

        except mysql.connector.Error as err:
            # Se der erro, mostra mensagem e lança exceção
            print(f"❌ Erro ao conectar: {err}")
            raise

    def _get_conexao(self):
        """
        Obtém uma conexão do pool.

        Retorna:
            Uma conexão MySQL pronta para uso

        Nota:
            Sempre feche a conexão após usar com conexao.close()
            Isso devolve a conexão para o pool (não fecha de verdade)
        """
        return self.pool.get_connection()

    # -------------------------------------------------------------------------
    # CRIAÇÃO DE TABELAS
    # -------------------------------------------------------------------------

    def _criar_tabelas(self):
        """
        Cria as tabelas do catálogo se não existirem.
        Executado automaticamente na inicialização.

        Tabelas criadas:
        - categorias: grupos de produtos (ex: Lanches, Bebidas)
        - produtos: itens do catálogo
        - configuracoes: dados da loja (nome, WhatsApp, cores)
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor()

        # ----- TABELA: CATEGORIAS -----
        # Agrupa os produtos em categorias
        # Exemplo: "Lanches", "Bebidas", "Sobremesas"
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS categorias (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(100) NOT NULL,
                imagem_url VARCHAR(500),
                ativo BOOLEAN DEFAULT TRUE,
                ordem INT DEFAULT 0,
                INDEX idx_ativo (ativo),
                INDEX idx_ordem (ordem)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        # Campos:
        # - id: identificador único (auto incrementa)
        # - nome: nome da categoria (ex: "Lanches")
        # - imagem_url: link da imagem no ImgBB
        # - ativo: se FALSE, não aparece no catálogo
        # - ordem: para ordenar as categorias (0, 1, 2...)
        # INDEX: índices para buscas mais rápidas

        # ----- TABELA: PRODUTOS -----
        # Itens que aparecem no catálogo
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS produtos (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(200) NOT NULL,
                descricao TEXT,
                preco DECIMAL(10, 2) NOT NULL,
                preco_promocional DECIMAL(10, 2),
                categoria_id INT NOT NULL,
                imagem_url VARCHAR(500),
                ativo BOOLEAN DEFAULT TRUE,
                destaque BOOLEAN DEFAULT FALSE,
                ordem INT DEFAULT 0,
                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (categoria_id) REFERENCES categorias(id),
                INDEX idx_categoria (categoria_id),
                INDEX idx_ativo (ativo),
                INDEX idx_destaque (destaque),
                INDEX idx_nome (nome)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        # Campos:
        # - id: identificador único
        # - nome: nome do produto (ex: "X-Burguer")
        # - descricao: descrição detalhada
        # - preco: preço normal (DECIMAL para dinheiro)
        # - preco_promocional: preço com desconto (opcional)
        # - categoria_id: ID da categoria (relacionamento)
        # - imagem_url: link da imagem no ImgBB
        # - ativo: se FALSE, não aparece no catálogo
        # - destaque: se TRUE, aparece em destaque
        # - ordem: para ordenar os produtos
        # - criado_em: data de criação automática
        # FOREIGN KEY: garante que categoria existe

        # ----- TABELA: CONFIGURAÇÕES -----
        # Dados personalizados da loja
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS configuracoes (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nome_loja VARCHAR(200) NOT NULL DEFAULT 'Minha Loja',
                logo_url VARCHAR(500),
                cor_primaria VARCHAR(7) DEFAULT '#007bff',
                cor_secundaria VARCHAR(7) DEFAULT '#6c757d',
                whatsapp VARCHAR(20),
                instagram VARCHAR(100),
                endereco TEXT,
                mostrar_precos BOOLEAN DEFAULT TRUE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        # Campos:
        # - nome_loja: nome que aparece no cabeçalho
        # - logo_url: link do logo
        # - cor_primaria: cor principal (#007bff = azul)
        # - cor_secundaria: cor secundária
        # - whatsapp: número com código do país (5511999999999)
        # - instagram: @ do Instagram
        # - endereco: endereço físico da loja
        # - mostrar_precos: se FALSE, esconde os preços

        # ----- ADICIONAR COLUNA tem_adicionais SE NÃO EXISTIR -----
        # Verifica se a coluna já existe antes de adicionar
        try:
            cursor.execute("""
                ALTER TABLE produtos ADD COLUMN tem_adicionais BOOLEAN DEFAULT FALSE
            """)
        except mysql.connector.Error:
            pass  # Coluna já existe, ignora o erro

        # ----- ADICIONAR COLUNA imagem_url_2 SE NÃO EXISTIR -----
        # Segunda imagem do produto (opcional)
        # Permite que cada produto tenha até 2 fotos no catálogo
        # A imagem_url_2 aparece como miniatura clicável na página de detalhe
        try:
            cursor.execute("""
                ALTER TABLE produtos ADD COLUMN imagem_url_2 VARCHAR(500)
            """)
        except mysql.connector.Error:
            pass  # Coluna já existe, ignora o erro

        # ----- TABELA: ADICIONAIS -----
        # Itens extras que podem ser adicionados aos produtos
        # Exemplo: "Gelo Triturado +R$2", "Red Bull +R$8"
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS adicionais (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(100) NOT NULL,
                preco DECIMAL(10, 2) DEFAULT 0.00,
                ativo BOOLEAN DEFAULT TRUE,
                ordem INT DEFAULT 0,
                INDEX idx_ativo (ativo)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        # Campos:
        # - id: identificador único
        # - nome: nome do adicional (ex: "Gelo Triturado")
        # - preco: valor adicional (pode ser 0, positivo ou negativo)
        # - ativo: se FALSE, não aparece para seleção
        # - ordem: para ordenar a lista

        # ----- TABELA: PRODUTO_ADICIONAIS -----
        # Relaciona quais adicionais cada produto pode ter
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS produto_adicionais (
                id INT AUTO_INCREMENT PRIMARY KEY,
                produto_id INT NOT NULL,
                adicional_id INT NOT NULL,
                FOREIGN KEY (produto_id) REFERENCES produtos(id) ON DELETE CASCADE,
                FOREIGN KEY (adicional_id) REFERENCES adicionais(id) ON DELETE CASCADE,
                UNIQUE KEY unique_produto_adicional (produto_id, adicional_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        # Campos:
        # - produto_id: ID do produto
        # - adicional_id: ID do adicional
        # - UNIQUE KEY: evita duplicatas (mesmo adicional 2x no mesmo produto)
        # - ON DELETE CASCADE: se deletar produto/adicional, remove o vínculo

        # ----- INSERIR CONFIGURAÇÃO PADRÃO -----
        # Se a tabela estiver vazia, insere configuração inicial
        cursor.execute("SELECT COUNT(*) FROM configuracoes")
        quantidade = cursor.fetchone()[0]

        if quantidade == 0:
            cursor.execute("""
                INSERT INTO configuracoes (nome_loja) VALUES ('Minha Loja')
            """)

        # Salva as alterações no banco
        conexao.commit()

        # Fecha cursor e devolve conexão ao pool
        cursor.close()
        conexao.close()

    # =========================================================================
    # MÉTODOS DE CONSULTA - CATEGORIAS
    # =========================================================================

    def listar_categorias(self) -> list:
        """
        Lista todas as categorias ativas.

        Retorna:
            Lista de dicionários com dados das categorias
            Exemplo: [{"id": 1, "nome": "Lanches", "total_produtos": 5}, ...]

        Ordenação:
            1. Por ordem (campo 'ordem')
            2. Por nome (alfabética)
        """
        conexao = self._get_conexao()

        # dictionary=True: retorna dicionário em vez de tupla
        # Assim podemos acessar por nome: categoria["nome"]
        cursor = conexao.cursor(dictionary=True)

        # Query com JOIN para contar produtos de cada categoria
        cursor.execute("""
            SELECT c.*, COUNT(p.id) as total_produtos
            FROM categorias c
            LEFT JOIN produtos p ON p.categoria_id = c.id AND p.ativo = TRUE
            WHERE c.ativo = TRUE
            GROUP BY c.id
            ORDER BY c.ordem ASC, c.nome ASC
        """)
        # Explicação da query:
        # - SELECT c.*: todos os campos da categoria
        # - COUNT(p.id): conta quantos produtos tem
        # - LEFT JOIN: inclui categorias mesmo sem produtos
        # - WHERE c.ativo = TRUE: só categorias ativas
        # - GROUP BY: agrupa por categoria para o COUNT funcionar
        # - ORDER BY: ordena por ordem e depois por nome

        categorias = cursor.fetchall()  # Pega todos os resultados

        cursor.close()
        conexao.close()

        return categorias

    def buscar_categoria(self, categoria_id: int) -> Optional[dict]:
        """
        Busca uma categoria pelo ID.

        Parâmetros:
            categoria_id: ID da categoria a buscar

        Retorna:
            Dicionário com dados da categoria ou None se não encontrar
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor(dictionary=True)

        # %s é placeholder para evitar SQL injection
        cursor.execute("""
            SELECT * FROM categorias
            WHERE id = %s AND ativo = TRUE
        """, (categoria_id,))  # Tupla com os valores

        categoria = cursor.fetchone()  # Pega um resultado (ou None)

        cursor.close()
        conexao.close()

        return categoria

    # =========================================================================
    # MÉTODOS DE CONSULTA - PRODUTOS
    # =========================================================================

    def listar_produtos_categoria(self, categoria_id: int) -> list:
        """
        Lista todos os produtos de uma categoria.

        Parâmetros:
            categoria_id: ID da categoria

        Retorna:
            Lista de dicionários com dados dos produtos

        Ordenação:
            1. Destaques primeiro
            2. Por ordem
            3. Por nome
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT * FROM produtos
            WHERE categoria_id = %s AND ativo = TRUE
            ORDER BY destaque DESC, ordem ASC, nome ASC
        """, (categoria_id,))
        # destaque DESC: produtos em destaque vêm primeiro (TRUE = 1, FALSE = 0)

        produtos = cursor.fetchall()

        cursor.close()
        conexao.close()

        return produtos

    def buscar_produto(self, produto_id: int) -> Optional[dict]:
        """
        Busca um produto pelo ID.

        Parâmetros:
            produto_id: ID do produto

        Retorna:
            Dicionário com dados do produto e nome da categoria
            ou None se não encontrar
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor(dictionary=True)

        # JOIN para trazer também o nome da categoria
        # COALESCE garante que tem_adicionais nunca seja NULL
        cursor.execute("""
            SELECT p.*, c.nome as categoria_nome,
                   COALESCE(p.tem_adicionais, FALSE) as tem_adicionais
            FROM produtos p
            JOIN categorias c ON c.id = p.categoria_id
            WHERE p.id = %s
        """, (produto_id,))

        produto = cursor.fetchone()

        cursor.close()
        conexao.close()

        return produto

    def buscar_produtos(self, termo: str) -> list:
        """
        Busca produtos pelo nome (campo de busca).

        Parâmetros:
            termo: texto a buscar no nome dos produtos

        Retorna:
            Lista de produtos que contêm o termo no nome
            Máximo de 50 resultados

        Exemplo:
            buscar_produtos("burg") -> encontra "X-Burguer", "Hamburguer", etc.
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor(dictionary=True)

        # LIKE com % busca em qualquer posição
        # %termo% = contém "termo" em qualquer lugar do nome
        cursor.execute("""
            SELECT p.*, c.nome as categoria_nome
            FROM produtos p
            JOIN categorias c ON c.id = p.categoria_id
            WHERE p.ativo = TRUE AND p.nome LIKE %s
            ORDER BY p.nome ASC
            LIMIT 50
        """, (f"%{termo}%",))  # f-string adiciona % antes e depois

        produtos = cursor.fetchall()

        cursor.close()
        conexao.close()

        return produtos

    def listar_destaques(self) -> list:
        """
        Lista produtos em destaque para a página inicial.

        Retorna:
            Lista dos 12 primeiros produtos marcados como destaque
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT p.*, c.nome as categoria_nome
            FROM produtos p
            JOIN categorias c ON c.id = p.categoria_id
            WHERE p.ativo = TRUE AND p.destaque = TRUE
            ORDER BY p.ordem ASC
            LIMIT 12
        """)

        produtos = cursor.fetchall()

        cursor.close()
        conexao.close()

        return produtos

    # =========================================================================
    # MÉTODOS DE CONSULTA - CONFIGURAÇÕES
    # =========================================================================

    def obter_configuracoes(self) -> dict:
        """
        Obtém as configurações da loja.

        Retorna:
            Dicionário com todas as configurações
            (nome_loja, whatsapp, cores, etc.)
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("SELECT * FROM configuracoes LIMIT 1")
        config = cursor.fetchone()

        cursor.close()
        conexao.close()

        # Retorna config ou dicionário vazio se não houver
        return config or {}

    # =========================================================================
    # MÉTODOS DE INSERÇÃO (para uso futuro - painel admin)
    # =========================================================================

    def adicionar_categoria(self, nome: str, imagem_url: str = None) -> int:
        """
        Adiciona uma nova categoria.

        Parâmetros:
            nome: nome da categoria
            imagem_url: link da imagem (opcional)

        Retorna:
            ID da categoria criada
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor()

        cursor.execute("""
            INSERT INTO categorias (nome, imagem_url)
            VALUES (%s, %s)
        """, (nome, imagem_url))

        conexao.commit()  # Salva no banco

        id_inserido = cursor.lastrowid  # Pega o ID gerado

        cursor.close()
        conexao.close()

        return id_inserido

    def adicionar_produto(self, nome: str, preco: float, categoria_id: int,
                          descricao: str = None, imagem_url: str = None) -> int:
        """
        Adiciona um novo produto.

        Parâmetros:
            nome: nome do produto
            preco: preço do produto
            categoria_id: ID da categoria
            descricao: descrição (opcional)
            imagem_url: link da imagem (opcional)

        Retorna:
            ID do produto criado
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor()

        cursor.execute("""
            INSERT INTO produtos (nome, descricao, preco, categoria_id, imagem_url)
            VALUES (%s, %s, %s, %s, %s)
        """, (nome, descricao, preco, categoria_id, imagem_url))

        conexao.commit()

        id_inserido = cursor.lastrowid

        cursor.close()
        conexao.close()

        return id_inserido

    # =========================================================================
    # METODOS DO ADMIN - CATEGORIAS
    # =========================================================================

    def atualizar_categoria(self, categoria_id: int, nome: str, imagem_url: str = None):
        """
        Atualiza uma categoria existente.
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor()

        cursor.execute("""
            UPDATE categorias
            SET nome = %s, imagem_url = %s
            WHERE id = %s
        """, (nome, imagem_url, categoria_id))

        conexao.commit()
        cursor.close()
        conexao.close()

    def excluir_categoria(self, categoria_id: int):
        """
        Apaga uma categoria PERMANENTEMENTE do banco de dados.

        ATENÇÃO: Esta ação não pode ser desfeita!
        Todos os produtos vinculados a esta categoria também serão apagados.

        Parâmetros:
            categoria_id: ID da categoria a ser excluída
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor()

        # ---------------------------------------------------------------------
        # PASSO 1: Apagar todos os produtos da categoria
        # ---------------------------------------------------------------------
        # Precisamos apagar os produtos primeiro porque eles têm uma
        # chave estrangeira (FK) apontando para a categoria.
        # Se tentarmos apagar a categoria primeiro, o banco dará erro.
        cursor.execute("""
            DELETE FROM produtos WHERE categoria_id = %s
        """, (categoria_id,))

        # ---------------------------------------------------------------------
        # PASSO 2: Apagar a categoria
        # ---------------------------------------------------------------------
        # Agora que não há mais produtos vinculados, podemos apagar a categoria
        cursor.execute("""
            DELETE FROM categorias WHERE id = %s
        """, (categoria_id,))

        conexao.commit()
        cursor.close()
        conexao.close()

    # =========================================================================
    # METODOS DO ADMIN - PRODUTOS
    # =========================================================================

    def listar_todos_produtos(self) -> list:
        """
        Lista TODOS os produtos (ativos e inativos) para o admin.
        Inclui o campo tem_adicionais para mostrar no card.
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT p.*, c.nome as categoria_nome,
                   COALESCE(p.tem_adicionais, FALSE) as tem_adicionais
            FROM produtos p
            JOIN categorias c ON c.id = p.categoria_id
            ORDER BY p.nome ASC
        """)

        produtos = cursor.fetchall()
        cursor.close()
        conexao.close()

        return produtos

    def adicionar_produto_completo(self, nome: str, preco: float, categoria_id: int,
                                    descricao: str = None, imagem_url: str = None,
                                    imagem_url_2: str = None,
                                    preco_promocional: float = None, destaque: bool = False) -> int:
        """
        Adiciona um novo produto com todos os campos.

        Parâmetros:
            nome: nome do produto
            preco: preço do produto
            categoria_id: ID da categoria
            descricao: descrição (opcional)
            imagem_url: link da primeira imagem (opcional)
            imagem_url_2: link da segunda imagem (opcional)
            preco_promocional: preço com desconto (opcional)
            destaque: se True, aparece em destaque

        Retorna:
            ID do produto criado
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor()

        cursor.execute("""
            INSERT INTO produtos (nome, descricao, preco, preco_promocional, categoria_id, imagem_url, imagem_url_2, destaque)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (nome, descricao, preco, preco_promocional, categoria_id, imagem_url, imagem_url_2, destaque))

        conexao.commit()
        id_inserido = cursor.lastrowid

        cursor.close()
        conexao.close()

        return id_inserido

    def atualizar_produto(self, produto_id: int, nome: str, preco: float, categoria_id: int,
                          descricao: str = None, imagem_url: str = None,
                          imagem_url_2: str = None,
                          preco_promocional: float = None, destaque: bool = False):
        """
        Atualiza um produto existente.

        Parâmetros:
            produto_id: ID do produto a atualizar
            nome: novo nome do produto
            preco: novo preço
            categoria_id: nova categoria
            descricao: nova descrição (opcional)
            imagem_url: nova URL da primeira imagem (opcional)
            imagem_url_2: nova URL da segunda imagem (opcional)
            preco_promocional: novo preço promocional (opcional)
            destaque: se True, marca como destaque
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor()

        cursor.execute("""
            UPDATE produtos
            SET nome = %s, descricao = %s, preco = %s, preco_promocional = %s,
                categoria_id = %s, imagem_url = %s, imagem_url_2 = %s, destaque = %s
            WHERE id = %s
        """, (nome, descricao, preco, preco_promocional, categoria_id, imagem_url, imagem_url_2, destaque, produto_id))

        conexao.commit()
        cursor.close()
        conexao.close()

    def excluir_produto(self, produto_id: int):
        """
        Apaga um produto PERMANENTEMENTE do banco de dados.

        ATENÇÃO: Esta ação não pode ser desfeita!
        O produto será removido completamente do sistema.

        Parâmetros:
            produto_id: ID do produto a ser excluído
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor()

        # Apaga o produto do banco de dados
        # Os vínculos com adicionais (tabela produto_adicionais) serão
        # removidos automaticamente se houver ON DELETE CASCADE configurado
        cursor.execute("""
            DELETE FROM produtos WHERE id = %s
        """, (produto_id,))

        conexao.commit()
        cursor.close()
        conexao.close()

    # =========================================================================
    # MÉTODOS DO ADMIN - ADICIONAIS
    # =========================================================================

    def listar_adicionais(self) -> list:
        """
        Lista todos os adicionais ativos.
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT * FROM adicionais
            WHERE ativo = TRUE
            ORDER BY ordem ASC, nome ASC
        """)

        adicionais = cursor.fetchall()
        cursor.close()
        conexao.close()

        return adicionais

    def listar_todos_adicionais(self) -> list:
        """
        Lista TODOS os adicionais (ativos e inativos) para o admin.
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT * FROM adicionais
            ORDER BY ordem ASC, nome ASC
        """)

        adicionais = cursor.fetchall()
        cursor.close()
        conexao.close()

        return adicionais

    def buscar_adicional(self, adicional_id: int) -> Optional[dict]:
        """
        Busca um adicional pelo ID.
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT * FROM adicionais WHERE id = %s
        """, (adicional_id,))

        adicional = cursor.fetchone()
        cursor.close()
        conexao.close()

        return adicional

    def adicionar_adicional(self, nome: str, preco: float = 0) -> int:
        """
        Adiciona um novo adicional.
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor()

        cursor.execute("""
            INSERT INTO adicionais (nome, preco)
            VALUES (%s, %s)
        """, (nome, preco))

        conexao.commit()
        id_inserido = cursor.lastrowid

        cursor.close()
        conexao.close()

        return id_inserido

    def atualizar_adicional(self, adicional_id: int, nome: str, preco: float = 0):
        """
        Atualiza um adicional existente.
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor()

        cursor.execute("""
            UPDATE adicionais
            SET nome = %s, preco = %s
            WHERE id = %s
        """, (nome, preco, adicional_id))

        conexao.commit()
        cursor.close()
        conexao.close()

    def excluir_adicional(self, adicional_id: int):
        """
        Apaga um adicional PERMANENTEMENTE do banco de dados.

        ATENÇÃO: Esta ação não pode ser desfeita!
        O adicional será removido de todos os produtos que o utilizavam.

        Parâmetros:
            adicional_id: ID do adicional a ser excluído
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor()

        # ---------------------------------------------------------------------
        # PASSO 1: Remover vínculos com produtos
        # ---------------------------------------------------------------------
        # A tabela produto_adicionais guarda quais adicionais cada produto tem.
        # Precisamos remover esses vínculos antes de apagar o adicional,
        # caso contrário o banco dará erro de chave estrangeira.
        cursor.execute("""
            DELETE FROM produto_adicionais WHERE adicional_id = %s
        """, (adicional_id,))

        # ---------------------------------------------------------------------
        # PASSO 2: Apagar o adicional
        # ---------------------------------------------------------------------
        # Agora que não há mais produtos vinculados, podemos apagar o adicional
        cursor.execute("""
            DELETE FROM adicionais WHERE id = %s
        """, (adicional_id,))

        conexao.commit()
        cursor.close()
        conexao.close()

    # =========================================================================
    # MÉTODOS DO ADMIN - PRODUTO_ADICIONAIS (Vinculo)
    # =========================================================================

    def listar_adicionais_produto(self, produto_id: int) -> list:
        """
        Lista os adicionais vinculados a um produto.
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT a.* FROM adicionais a
            JOIN produto_adicionais pa ON pa.adicional_id = a.id
            WHERE pa.produto_id = %s AND a.ativo = TRUE
            ORDER BY a.ordem ASC, a.nome ASC
        """, (produto_id,))

        adicionais = cursor.fetchall()
        cursor.close()
        conexao.close()

        return adicionais

    def vincular_adicionais_produto(self, produto_id: int, adicionais_ids: list):
        """
        Vincula uma lista de adicionais a um produto.
        Remove vínculos antigos e adiciona os novos.
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor()

        # Remove vínculos antigos
        cursor.execute("""
            DELETE FROM produto_adicionais WHERE produto_id = %s
        """, (produto_id,))

        # Adiciona novos vínculos
        for adicional_id in adicionais_ids:
            cursor.execute("""
                INSERT INTO produto_adicionais (produto_id, adicional_id)
                VALUES (%s, %s)
            """, (produto_id, adicional_id))

        conexao.commit()
        cursor.close()
        conexao.close()

    def atualizar_tem_adicionais(self, produto_id: int, tem_adicionais: bool):
        """
        Atualiza se o produto aceita adicionais ou não.
        """
        conexao = self._get_conexao()
        cursor = conexao.cursor()

        cursor.execute("""
            UPDATE produtos SET tem_adicionais = %s WHERE id = %s
        """, (tem_adicionais, produto_id))

        conexao.commit()
        cursor.close()
        conexao.close()

    # =========================================================================
    # ENCERRAMENTO
    # =========================================================================

    def fechar(self):
        """
        Fecha o pool de conexões.
        Chamado quando o servidor para.

        Nota:
            O pool do MySQL Connector gerencia as conexões automaticamente,
            então não precisamos fazer nada especial aqui.
        """
        print("🔌 Pool de conexões encerrado")
        pass  # Pool é gerenciado automaticamente pelo MySQL Connector
