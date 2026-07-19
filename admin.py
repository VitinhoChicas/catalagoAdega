# =============================================================================
# PAINEL ADMINISTRATIVO - ROTAS DO ADMIN
# =============================================================================
# Este arquivo contem todas as rotas do painel administrativo:
# - Login/Logout
# - Dashboard
# - CRUD de Categorias
# - CRUD de Produtos
# - Upload de Imagens
# =============================================================================

import os
import httpx
from fastapi import APIRouter, Request, Form, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from auth import (
    verify_password,
    is_admin_logged_in,
    login_response,
    logout_response
)

# -----------------------------------------------------------------------------
# CONFIGURACAO
# -----------------------------------------------------------------------------

# Cria o router do admin (prefixo /admin)
router = APIRouter(prefix="/admin", tags=["admin"])

# Templates HTML
templates = Jinja2Templates(directory="templates")

# Chave da API do ImgBB (cadastre gratis em https://imgbb.com/)
# Coloque no arquivo .env: IMGBB_API_KEY=sua_chave
IMGBB_API_KEY = os.getenv("IMGBB_API_KEY", "")


# -----------------------------------------------------------------------------
# FUNCAO AUXILIAR - VERIFICAR LOGIN
# -----------------------------------------------------------------------------

def check_admin(request: Request):
    """
    Verifica se o admin esta logado.
    Se nao estiver, redireciona para o login.
    """
    if not is_admin_logged_in(request):
        return RedirectResponse(url="/admin/login", status_code=303)
    return None


# =============================================================================
# ROTAS DE AUTENTICACAO
# =============================================================================

@router.get("/login", response_class=HTMLResponse)
async def pagina_login(request: Request):
    """
    Pagina de login do admin.
    """
    # Se ja esta logado, redireciona para o dashboard
    if is_admin_logged_in(request):
        return RedirectResponse(url="/admin", status_code=303)

    return templates.TemplateResponse(
        "admin/login.html",
        {"request": request, "erro": None}
    )


@router.post("/login")
async def fazer_login(request: Request, senha: str = Form(...)):
    """
    Processa o login do admin.
    """
    # Verifica a senha
    if verify_password(senha):
        # Senha correta - cria sessao e redireciona
        return login_response("/admin")
    else:
        # Senha incorreta - mostra erro
        return templates.TemplateResponse(
            "admin/login.html",
            {"request": request, "erro": "Senha incorreta!"},
            status_code=401
        )


@router.get("/logout")
async def fazer_logout():
    """
    Faz logout do admin.
    """
    return logout_response("/admin/login")


# =============================================================================
# ROTA PRINCIPAL DO ADMIN - REDIRECIONA PARA PRODUTOS
# =============================================================================

@router.get("")
async def admin_root(request: Request):
    """
    Rota principal do admin.
    Redireciona para a lista de produtos.
    """
    # Verifica login
    redirect = check_admin(request)
    if redirect:
        return redirect

    # Redireciona para a página de produtos
    return RedirectResponse(url="/admin/produtos", status_code=303)


# =============================================================================
# CRUD DE CATEGORIAS
# =============================================================================

@router.get("/categorias", response_class=HTMLResponse)
async def listar_categorias_admin(request: Request):
    """
    Lista todas as categorias para gerenciamento.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    db = request.app.state.db
    categorias = db.listar_categorias()

    return templates.TemplateResponse(
        "admin/categorias.html",
        {"request": request, "categorias": categorias}
    )


@router.get("/categorias/nova", response_class=HTMLResponse)
async def form_nova_categoria(request: Request):
    """
    Formulario para criar nova categoria.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    return templates.TemplateResponse(
        "admin/categoria_form.html",
        {"request": request, "categoria": None, "modo": "nova"}
    )


@router.post("/categorias/nova")
async def criar_categoria(
    request: Request,
    nome: str = Form(...),
    imagem_url: str = Form("")
):
    """
    Cria uma nova categoria.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    db = request.app.state.db
    db.adicionar_categoria(nome, imagem_url if imagem_url else None)

    return RedirectResponse(url="/admin/categorias", status_code=303)


@router.get("/categorias/editar/{categoria_id}", response_class=HTMLResponse)
async def form_editar_categoria(request: Request, categoria_id: int):
    """
    Formulario para editar categoria existente.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    db = request.app.state.db
    categoria = db.buscar_categoria(categoria_id)

    if not categoria:
        raise HTTPException(status_code=404, detail="Categoria nao encontrada")

    return templates.TemplateResponse(
        "admin/categoria_form.html",
        {"request": request, "categoria": categoria, "modo": "editar"}
    )


@router.post("/categorias/editar/{categoria_id}")
async def atualizar_categoria(
    request: Request,
    categoria_id: int,
    nome: str = Form(...),
    imagem_url: str = Form("")
):
    """
    Atualiza uma categoria existente.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    db = request.app.state.db
    db.atualizar_categoria(categoria_id, nome, imagem_url if imagem_url else None)

    return RedirectResponse(url="/admin/categorias", status_code=303)


@router.post("/categorias/excluir/{categoria_id}")
async def excluir_categoria(request: Request, categoria_id: int):
    """
    Exclui (desativa) uma categoria.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    db = request.app.state.db
    db.excluir_categoria(categoria_id)

    return RedirectResponse(url="/admin/categorias", status_code=303)


# =============================================================================
# CRUD DE PRODUTOS
# =============================================================================

@router.get("/produtos", response_class=HTMLResponse)
async def listar_produtos_admin(request: Request):
    """
    Lista todos os produtos para gerenciamento.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    db = request.app.state.db
    produtos = db.listar_todos_produtos()
    categorias = db.listar_categorias()

    return templates.TemplateResponse(
        "admin/produtos.html",
        {"request": request, "produtos": produtos, "categorias": categorias}
    )


@router.get("/produtos/novo", response_class=HTMLResponse)
async def form_novo_produto(request: Request):
    """
    Formulario para criar novo produto.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    db = request.app.state.db
    categorias = db.listar_categorias()

    return templates.TemplateResponse(
        "admin/produto_form.html",
        {"request": request, "produto": None, "categorias": categorias, "modo": "novo"}
    )


@router.post("/produtos/novo")
async def criar_produto(
    request: Request,
    nome: str = Form(...),              # Nome do produto (obrigatório)
    descricao: str = Form(""),          # Descrição do produto (opcional)
    preco: float = Form(...),           # Preço normal (obrigatório)
    preco_promocional: float = Form(None),  # Preço com desconto (opcional)
    categoria_id: int = Form(...),      # ID da categoria (obrigatório)
    imagem_url: str = Form(""),         # URL da primeira imagem (opcional)
    imagem_url_2: str = Form(""),       # URL da segunda imagem (opcional)
    destaque: bool = Form(False)        # Marcar como destaque (opcional)
):
    """
    Cria um novo produto.
    Recebe os dados do formulário e salva no banco de dados.
    Suporta até 2 imagens por produto.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    db = request.app.state.db
    db.adicionar_produto_completo(
        nome=nome,
        descricao=descricao if descricao else None,
        preco=preco,
        preco_promocional=preco_promocional if preco_promocional else None,
        categoria_id=categoria_id,
        imagem_url=imagem_url if imagem_url else None,
        imagem_url_2=imagem_url_2 if imagem_url_2 else None,
        destaque=destaque
    )

    return RedirectResponse(url="/admin/produtos", status_code=303)


@router.get("/produtos/editar/{produto_id}", response_class=HTMLResponse)
async def form_editar_produto(request: Request, produto_id: int):
    """
    Formulario para editar produto existente.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    db = request.app.state.db
    produto = db.buscar_produto(produto_id)
    categorias = db.listar_categorias()

    if not produto:
        raise HTTPException(status_code=404, detail="Produto nao encontrado")

    return templates.TemplateResponse(
        "admin/produto_form.html",
        {"request": request, "produto": produto, "categorias": categorias, "modo": "editar"}
    )


@router.post("/produtos/editar/{produto_id}")
async def atualizar_produto(
    request: Request,
    produto_id: int,                    # ID do produto a editar (vem da URL)
    nome: str = Form(...),              # Nome do produto (obrigatório)
    descricao: str = Form(""),          # Descrição do produto (opcional)
    preco: float = Form(...),           # Preço normal (obrigatório)
    preco_promocional: float = Form(None),  # Preço com desconto (opcional)
    categoria_id: int = Form(...),      # ID da categoria (obrigatório)
    imagem_url: str = Form(""),         # URL da primeira imagem (opcional)
    imagem_url_2: str = Form(""),       # URL da segunda imagem (opcional)
    destaque: bool = Form(False)        # Marcar como destaque (opcional)
):
    """
    Atualiza um produto existente.
    Recebe os dados do formulário e atualiza no banco de dados.
    Suporta até 2 imagens por produto.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    db = request.app.state.db
    db.atualizar_produto(
        produto_id=produto_id,
        nome=nome,
        descricao=descricao if descricao else None,
        preco=preco,
        preco_promocional=preco_promocional if preco_promocional else None,
        categoria_id=categoria_id,
        imagem_url=imagem_url if imagem_url else None,
        imagem_url_2=imagem_url_2 if imagem_url_2 else None,
        destaque=destaque
    )

    return RedirectResponse(url="/admin/produtos", status_code=303)


@router.post("/produtos/excluir/{produto_id}")
async def excluir_produto(request: Request, produto_id: int):
    """
    Exclui (desativa) um produto.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    db = request.app.state.db
    db.excluir_produto(produto_id)

    return RedirectResponse(url="/admin/produtos", status_code=303)


# =============================================================================
# UPLOAD DE IMAGENS
# =============================================================================

@router.post("/upload-imagem")
async def upload_imagem(request: Request, imagem: UploadFile = File(...)):
    """
    Faz upload de uma imagem para o ImgBB.
    Retorna a URL da imagem hospedada.

    A imagem é comprimida antes do upload para:
    - Máximo 1200px de largura (mantém proporção)
    - Qualidade 80% (JPEG)
    - Isso deixa o upload MUITO mais rápido
    """
    redirect = check_admin(request)
    if redirect:
        return JSONResponse({"erro": "Nao autorizado"}, status_code=401)

    # Verifica se tem chave do ImgBB
    if not IMGBB_API_KEY:
        return JSONResponse(
            {"erro": "Chave do ImgBB nao configurada. Adicione IMGBB_API_KEY no .env"},
            status_code=400
        )

    try:
        # =====================================================================
        # PASSO 1: Ler e comprimir a imagem
        # =====================================================================
        from PIL import Image
        import io
        import base64

        # Lê o conteúdo da imagem
        conteudo = await imagem.read()

        # Abre a imagem com Pillow
        img = Image.open(io.BytesIO(conteudo))

        # Converte para RGB se necessário (PNG com transparência, etc)
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')

        # Redimensiona se for maior que 1200px de largura
        largura_max = 1200
        if img.width > largura_max:
            # Calcula a proporção para manter o aspecto
            proporcao = largura_max / img.width
            nova_altura = int(img.height * proporcao)
            img = img.resize((largura_max, nova_altura), Image.LANCZOS)

        # Salva em memória com compressão JPEG 80%
        buffer = io.BytesIO()
        img.save(buffer, format='JPEG', quality=80, optimize=True)
        conteudo_comprimido = buffer.getvalue()

        # =====================================================================
        # PASSO 2: Converter para base64 e enviar para ImgBB
        # =====================================================================
        imagem_base64 = base64.b64encode(conteudo_comprimido).decode("utf-8")

        # Envia para o ImgBB
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.imgbb.com/1/upload",
                data={
                    "key": IMGBB_API_KEY,
                    "image": imagem_base64,
                    "name": imagem.filename
                },
                timeout=30.0
            )

        # Processa resposta
        if response.status_code == 200:
            dados = response.json()
            if dados.get("success"):
                url = dados["data"]["url"]
                return JSONResponse({"url": url})

        return JSONResponse(
            {"erro": "Erro ao fazer upload da imagem"},
            status_code=400
        )

    except Exception as e:
        return JSONResponse(
            {"erro": f"Erro: {str(e)}"},
            status_code=500
        )


# =============================================================================
# CRUD DE ADICIONAIS
# =============================================================================

@router.get("/adicionais", response_class=HTMLResponse)
async def listar_adicionais_admin(request: Request):
    """
    Lista todos os adicionais para gerenciamento.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    db = request.app.state.db
    adicionais = db.listar_todos_adicionais()

    return templates.TemplateResponse(
        "admin/adicionais.html",
        {"request": request, "adicionais": adicionais}
    )


@router.get("/adicionais/novo", response_class=HTMLResponse)
async def form_novo_adicional(request: Request):
    """
    Formulario para criar novo adicional.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    return templates.TemplateResponse(
        "admin/adicional_form.html",
        {"request": request, "adicional": None, "modo": "novo"}
    )


@router.post("/adicionais/novo")
async def criar_adicional(
    request: Request,
    nome: str = Form(...),
    preco: float = Form(0)
):
    """
    Cria um novo adicional.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    db = request.app.state.db
    db.adicionar_adicional(nome, preco)

    return RedirectResponse(url="/admin/adicionais", status_code=303)


@router.get("/adicionais/editar/{adicional_id}", response_class=HTMLResponse)
async def form_editar_adicional(request: Request, adicional_id: int):
    """
    Formulario para editar adicional existente.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    db = request.app.state.db
    adicional = db.buscar_adicional(adicional_id)

    if not adicional:
        raise HTTPException(status_code=404, detail="Adicional nao encontrado")

    return templates.TemplateResponse(
        "admin/adicional_form.html",
        {"request": request, "adicional": adicional, "modo": "editar"}
    )


@router.post("/adicionais/editar/{adicional_id}")
async def atualizar_adicional(
    request: Request,
    adicional_id: int,
    nome: str = Form(...),
    preco: float = Form(0)
):
    """
    Atualiza um adicional existente.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    db = request.app.state.db
    db.atualizar_adicional(adicional_id, nome, preco)

    return RedirectResponse(url="/admin/adicionais", status_code=303)


@router.post("/adicionais/excluir/{adicional_id}")
async def excluir_adicional(request: Request, adicional_id: int):
    """
    Exclui (desativa) um adicional.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    db = request.app.state.db
    db.excluir_adicional(adicional_id)

    return RedirectResponse(url="/admin/adicionais", status_code=303)


# =============================================================================
# VINCULAR ADICIONAIS AO PRODUTO
# =============================================================================

@router.get("/produtos/{produto_id}/adicionais", response_class=HTMLResponse)
async def gerenciar_adicionais_produto(request: Request, produto_id: int):
    """
    Pagina para gerenciar os adicionais de um produto.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    db = request.app.state.db
    produto = db.buscar_produto(produto_id)

    if not produto:
        raise HTTPException(status_code=404, detail="Produto nao encontrado")

    # Lista todos os adicionais e marca os que estão vinculados
    todos_adicionais = db.listar_todos_adicionais()
    adicionais_produto = db.listar_adicionais_produto(produto_id)
    ids_vinculados = [a["id"] for a in adicionais_produto]

    return templates.TemplateResponse(
        "admin/produto_adicionais.html",
        {
            "request": request,
            "produto": produto,
            "adicionais": todos_adicionais,
            "ids_vinculados": ids_vinculados
        }
    )


@router.post("/produtos/{produto_id}/adicionais")
async def salvar_adicionais_produto(request: Request, produto_id: int):
    """
    Salva os adicionais vinculados a um produto.
    """
    redirect = check_admin(request)
    if redirect:
        return redirect

    db = request.app.state.db

    # Pega os dados do formulário
    form_data = await request.form()

    # Verifica se tem_adicionais está marcado
    tem_adicionais = "tem_adicionais" in form_data

    # Pega os IDs dos adicionais selecionados
    adicionais_ids = form_data.getlist("adicionais")
    adicionais_ids = [int(id) for id in adicionais_ids if id]

    # Atualiza o produto
    db.atualizar_tem_adicionais(produto_id, tem_adicionais)

    # Vincula os adicionais
    if tem_adicionais and adicionais_ids:
        db.vincular_adicionais_produto(produto_id, adicionais_ids)
    else:
        db.vincular_adicionais_produto(produto_id, [])

    return RedirectResponse(url="/admin/produtos", status_code=303)
