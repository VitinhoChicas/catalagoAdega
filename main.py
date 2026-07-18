# =============================================================================
# CATÁLOGO WEB - SERVIDOR PRINCIPAL
# =============================================================================
# Este arquivo é o coração do sistema. Ele:
# 1. Inicia o servidor web (FastAPI)
# 2. Define as rotas (URLs que o usuário pode acessar)
# 3. Conecta com o banco de dados
# 4. Renderiza as páginas HTML
# =============================================================================

# -----------------------------------------------------------------------------
# IMPORTAÇÕES
# -----------------------------------------------------------------------------
# FastAPI: framework web rápido para criar APIs e sites
from fastapi import FastAPI, Request, HTTPException

# HTMLResponse: tipo de resposta que retorna HTML (páginas web)
from fastapi.responses import HTMLResponse

# StaticFiles: serve arquivos estáticos (CSS, JS, imagens)
from fastapi.staticfiles import StaticFiles

# Jinja2Templates: sistema de templates para renderizar HTML com dados
from fastapi.templating import Jinja2Templates

# GZipMiddleware: comprime as respostas para carregar mais rápido
from fastapi.middleware.gzip import GZipMiddleware

# BaseHTTPMiddleware: base para criar middlewares customizados
from starlette.middleware.base import BaseHTTPMiddleware

# Path: para trabalhar com caminhos de arquivos
from pathlib import Path

# Diretório base do projeto (onde está o main.py)
BASE_DIR = Path(__file__).resolve().parent

# asynccontextmanager: gerencia o ciclo de vida do app (início/fim)
from contextlib import asynccontextmanager

# uvicorn: servidor ASGI que roda o FastAPI
import uvicorn

# Database: nossa classe de conexão com o banco (arquivo database.py)
from database import Database

# Admin: rotas do painel administrativo
from admin import router as admin_router


# =============================================================================
# CICLO DE VIDA DO APP
# =============================================================================
# Esta função é executada quando o servidor INICIA e quando PARA
# Usamos para conectar e desconectar do banco de dados

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Gerencia o ciclo de vida da aplicação.
    - Startup: Executa quando o servidor inicia
    - Shutdown: Executa quando o servidor para
    """
    # ----- STARTUP (servidor iniciando) -----
    # Cria conexão com o banco e guarda no estado do app
    # Assim todas as rotas podem acessar o banco
    app.state.db = Database()
    print("✅ Servidor iniciado!")

    # yield = o servidor roda aqui (entre startup e shutdown)
    yield

    # ----- SHUTDOWN (servidor parando) -----
    # Fecha a conexão com o banco
    app.state.db.fechar()
    print("❌ Servidor parado!")


# =============================================================================
# CRIAÇÃO DO APP
# =============================================================================
# Cria a instância principal do FastAPI

app = FastAPI(
    title="Catálogo Web",           # Nome do app (aparece na documentação)
    description="Sistema de catálogo online",  # Descrição
    lifespan=lifespan               # Função de ciclo de vida definida acima
)


# =============================================================================
# MIDDLEWARES
# =============================================================================
# Middlewares são "filtros" que processam TODAS as requisições
# Executam ANTES e DEPOIS de cada rota

# -----------------------------------------------------------------------------
# MIDDLEWARE 1: Compressão GZIP
# -----------------------------------------------------------------------------
# Comprime as respostas para o navegador
# Reduz o tamanho em ~70%, fazendo o site carregar mais rápido
# minimum_size=500: só comprime se a resposta tiver mais de 500 bytes

app.add_middleware(GZipMiddleware, minimum_size=500)


# -----------------------------------------------------------------------------
# MIDDLEWARE 2: Cache de Arquivos
# -----------------------------------------------------------------------------
# Define por quanto tempo o navegador deve guardar os arquivos em cache
# Isso evita que o usuário baixe os mesmos arquivos toda vez

class CacheMiddleware(BaseHTTPMiddleware):
    """
    Middleware que adiciona cabeçalhos de cache nas respostas.
    - Arquivos estáticos (CSS, JS): cache de 1 ano
    - Páginas principais: cache de 5 minutos
    """

    async def dispatch(self, request: Request, call_next):
        # Processa a requisição normalmente
        response = await call_next(request)

        # Se for arquivo estático (CSS, JS, imagens da pasta /static)
        if request.url.path.startswith("/static"):
            # Cache de 1 ano (31536000 segundos)
            # O navegador não vai baixar de novo por 1 ano
            response.headers["Cache-Control"] = "public, max-age=31536000"

        # Se for página inicial ou categorias
        elif request.url.path in ["/", "/categorias"]:
            # Cache de 5 minutos (300 segundos)
            # Permite que atualizações apareçam relativamente rápido
            response.headers["Cache-Control"] = "public, max-age=300"

        return response

# Adiciona o middleware ao app
app.add_middleware(CacheMiddleware)


# =============================================================================
# ARQUIVOS ESTÁTICOS E TEMPLATES
# =============================================================================

# -----------------------------------------------------------------------------
# Arquivos Estáticos
# -----------------------------------------------------------------------------
# Monta a pasta "static" na URL "/static"
# Exemplo: /static/style.css vai buscar o arquivo static/style.css

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


# -----------------------------------------------------------------------------
# Templates HTML
# -----------------------------------------------------------------------------
# Configura a pasta onde ficam os arquivos HTML (templates)
# Jinja2 permite usar variáveis e loops dentro do HTML

templates = Jinja2Templates(directory=BASE_DIR / "templates")


# -----------------------------------------------------------------------------
# Rotas do Admin
# -----------------------------------------------------------------------------
# Inclui todas as rotas do painel administrativo (prefixo /admin)

app.include_router(admin_router)


# =============================================================================
# ROTAS DO CATÁLOGO
# =============================================================================
# Rotas são as URLs que o usuário pode acessar
# Cada rota retorna uma página HTML diferente

# -----------------------------------------------------------------------------
# ROTA: Página Inicial (/)
# -----------------------------------------------------------------------------
# URL: http://seusite.com/
# Mostra todas as categorias disponíveis

@app.get("/", response_class=HTMLResponse)
async def pagina_inicial(request: Request):
    """
    Página inicial do catálogo.
    Lista todas as categorias com imagem e quantidade de produtos.
    """
    # Pega a conexão com o banco do estado do app
    db = request.app.state.db

    # Busca todas as categorias ativas no banco
    categorias = db.listar_categorias()

    # Renderiza o template HTML e retorna
    # request: obrigatório para o Jinja2
    # categorias: lista de categorias para mostrar na página
    # titulo: título que aparece na aba do navegador
    return templates.TemplateResponse(
        "index.html",  # Arquivo HTML a ser renderizado
        {
            "request": request,
            "categorias": categorias,
            "titulo": "Catálogo"
        }
    )


# -----------------------------------------------------------------------------
# ROTA: Página de Produtos (/categoria/ID)
# -----------------------------------------------------------------------------
# URL: http://seusite.com/categoria/1
# Mostra todos os produtos de uma categoria específica

@app.get("/categoria/{categoria_id}", response_class=HTMLResponse)
async def pagina_produtos(request: Request, categoria_id: int):
    """
    Página de produtos de uma categoria.
    Mostra todos os produtos que pertencem à categoria selecionada.

    Parâmetros:
        categoria_id: ID da categoria (vem da URL)
    """
    db = request.app.state.db

    # Busca a categoria pelo ID
    categoria = db.buscar_categoria(categoria_id)

    # Se não encontrou, retorna erro 404 (página não encontrada)
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoria não encontrada")

    # Busca todos os produtos dessa categoria
    produtos = db.listar_produtos_categoria(categoria_id)

    # Renderiza a página de produtos
    return templates.TemplateResponse(
        "produtos.html",
        {
            "request": request,
            "categoria": categoria,    # Dados da categoria
            "produtos": produtos,      # Lista de produtos
            "titulo": categoria["nome"]  # Título = nome da categoria
        }
    )


# -----------------------------------------------------------------------------
# ROTA: Detalhe do Produto (/produto/ID)
# -----------------------------------------------------------------------------
# URL: http://seusite.com/produto/5
# Mostra os detalhes de um produto específico

@app.get("/produto/{produto_id}", response_class=HTMLResponse)
async def pagina_produto(request: Request, produto_id: int):
    """
    Página de detalhe de um produto.
    Mostra imagem grande, descrição completa e preço.

    Parâmetros:
        produto_id: ID do produto (vem da URL)
    """
    db = request.app.state.db

    # Busca o produto pelo ID
    produto = db.buscar_produto(produto_id)

    # Se não encontrou, retorna erro 404
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")

    # -------------------------------------------------------------------------
    # ADICIONAIS DO PRODUTO
    # -------------------------------------------------------------------------
    # Busca os adicionais vinculados ao produto (se tiver)
    # Os adicionais são itens extras como: Gelo, Limão, Red Bull, etc.
    # Só busca se o produto tiver a flag "tem_adicionais" marcada no admin
    # -------------------------------------------------------------------------
    adicionais = []
    if produto.get("tem_adicionais"):
        adicionais = db.listar_adicionais_produto(produto_id)

    # Busca configurações para obter o número do WhatsApp
    config = db.obter_configuracoes()
    whatsapp = config.get("whatsapp", "") or "5511989940598"

    # Renderiza a página de detalhe
    # Passa o produto e os adicionais para o template
    return templates.TemplateResponse(
        "produto_detalhe.html",
        {
            "request": request,
            "produto": produto,         # Dados do produto (nome, preço, imagens, etc.)
            "adicionais": adicionais,   # Lista de adicionais vinculados
            "whatsapp": whatsapp,       # Número do WhatsApp para contato
            "titulo": produto["nome"]   # Título da página (nome do produto)
        }
    )


# -----------------------------------------------------------------------------
# ROTA: Busca de Produtos (/buscar?q=termo)
# -----------------------------------------------------------------------------
# URL: http://seusite.com/buscar?q=hamburguer
# Busca produtos pelo nome

@app.get("/buscar", response_class=HTMLResponse)
async def buscar_produtos(request: Request, q: str = ""):
    """
    Página de resultados de busca.
    Busca produtos que contenham o termo digitado no nome.

    Parâmetros:
        q: termo de busca (vem da URL como ?q=termo)
    """
    db = request.app.state.db

    # Lista vazia de produtos (caso não tenha busca)
    produtos = []

    # Só busca se o termo tiver pelo menos 2 caracteres
    # Isso evita buscas muito genéricas como "a" ou "e"
    if q and len(q) >= 2:
        produtos = db.buscar_produtos(q)

    # Renderiza a página de resultados
    return templates.TemplateResponse(
        "busca.html",
        {
            "request": request,
            "produtos": produtos,  # Produtos encontrados
            "termo": q,            # Termo buscado (para mostrar na página)
            "titulo": f"Busca: {q}"
        }
    )


# -----------------------------------------------------------------------------
# ROTA: Carrinho de Compras (/carrinho)
# -----------------------------------------------------------------------------
# URL: http://seusite.com/carrinho
# Exibe os itens no carrinho (gerenciado via JavaScript/localStorage)

@app.get("/carrinho", response_class=HTMLResponse)
async def pagina_carrinho(request: Request):
    """
    Página do carrinho de compras.
    O carrinho é gerenciado via JavaScript no navegador do usuário.
    Esta rota apenas renderiza a página; os dados vêm do localStorage.
    """
    db = request.app.state.db

    # Busca configurações para obter o número do WhatsApp
    config = db.obter_configuracoes()
    whatsapp = config.get("whatsapp", "") or "5511989940598"

    return templates.TemplateResponse(
        "carrinho.html",
        {
            "request": request,
            "whatsapp": whatsapp,
            "titulo": "Carrinho"
        }
    )


# -----------------------------------------------------------------------------
# ROTA: Sobre a Loja (/sobre)
# -----------------------------------------------------------------------------
# URL: http://seusite.com/sobre
# Exibe informações sobre a loja (quem somos, contato, horários)

@app.get("/sobre", response_class=HTMLResponse)
async def pagina_sobre(request: Request):
    """
    Página "Sobre Nós" com informações da loja.
    Mostra dados de contato, horários e descrição.
    """
    db = request.app.state.db

    # Busca configurações da loja
    config = db.obter_configuracoes()

    return templates.TemplateResponse(
        "sobre.html",
        {
            "request": request,
            "config": config,
            "titulo": "Sobre Nós"
        }
    )


# -----------------------------------------------------------------------------
# ROTA: Sistema (/sistema)
# -----------------------------------------------------------------------------
# URL: http://seusite.com/sistema
# Exibe informações sobre a empresa desenvolvedora do sistema

@app.get("/sistema", response_class=HTMLResponse)
async def pagina_sistema(request: Request):
    """
    Página "Sistema" com informações da empresa desenvolvedora.
    Mostra serviços oferecidos e contato para novos projetos.
    """
    return templates.TemplateResponse(
        "sistema.html",
        {
            "request": request,
            "titulo": "Sistema"
        }
    )


# =============================================================================
# HEALTH CHECK
# =============================================================================
# Rota especial para o Railway verificar se o servidor está funcionando
# O Railway acessa essa URL periodicamente para saber se está tudo OK

@app.get("/health")
async def health_check():
    """
    Endpoint de verificação de saúde.
    Retorna status "ok" se o servidor estiver funcionando.
    Usado pelo Railway para monitoramento.
    """
    return {"status": "ok"}


# =============================================================================
# EXECUÇÃO LOCAL
# =============================================================================
# Este bloco só executa quando você roda: python main.py
# Não executa quando o Railway importa o arquivo

if __name__ == "__main__":
    # Inicia o servidor uvicorn
    uvicorn.run(
        "main:app",      # Arquivo:variável (main.py, variável app)
        host="0.0.0.0",  # Aceita conexões de qualquer IP
        port=8000,       # Porta do servidor
        reload=True      # Reinicia automaticamente ao editar o código
    )

    # Após iniciar, acesse: http://localhost:8000
