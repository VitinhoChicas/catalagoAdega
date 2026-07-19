# =============================================================================
# SISTEMA DE AUTENTICACAO DO ADMIN
# =============================================================================
# Este arquivo gerencia:
# 1. Login/Logout do admin
# 2. Protecao das rotas administrativas
# 3. Sessoes seguras com cookies
# =============================================================================

import os
import hashlib
import secrets
from functools import wraps
from fastapi import Request, HTTPException
from fastapi.responses import RedirectResponse
from itsdangerous import URLSafeTimedSerializer

# -----------------------------------------------------------------------------
# CONFIGURACAO DE SEGURANCA
# -----------------------------------------------------------------------------

# Chave secreta para assinar cookies
# IMPORTANTE: No Railway, defina a variavel SECRET_KEY nas variaveis de ambiente
# Se nao definir, uma chave fixa sera usada (menos seguro, mas funciona)
SECRET_KEY = os.getenv("SECRET_KEY", "adegadochefin2024defaultkey123456")

# Senha do admin (padrao: admin123 - MUDE ISSO!)
# Voce pode mudar no arquivo .env: ADMIN_PASSWORD=suasenha
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

# Nome do cookie de sessao
SESSION_COOKIE = "admin_session"

# Tempo de expiracao da sessao (em segundos) - 24 horas
SESSION_EXPIRY = 86400

# Serializador para criar tokens seguros
serializer = URLSafeTimedSerializer(SECRET_KEY)


# -----------------------------------------------------------------------------
# FUNCOES DE AUTENTICACAO
# -----------------------------------------------------------------------------

def hash_password(password: str) -> str:
    """
    Cria um hash da senha para comparacao segura.
    Nunca armazenamos a senha em texto puro!
    """
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password: str) -> bool:
    """
    Verifica se a senha informada esta correta.
    Compara o hash da senha informada com o hash da senha correta.
    """
    return hash_password(password) == hash_password(ADMIN_PASSWORD)


def create_session_token() -> str:
    """
    Cria um token de sessao seguro.
    Este token e armazenado no cookie do navegador.
    """
    # Dados da sessao (podemos adicionar mais info se necessario)
    session_data = {"logged_in": True}

    # Serializa os dados com assinatura criptografica
    return serializer.dumps(session_data)


def verify_session_token(token: str) -> bool:
    """
    Verifica se o token de sessao e valido.
    Retorna True se valido, False se invalido ou expirado.
    """
    try:
        # Tenta deserializar o token (max_age = tempo de expiracao)
        serializer.loads(token, max_age=SESSION_EXPIRY)
        return True
    except:
        return False


def is_admin_logged_in(request: Request) -> bool:
    """
    Verifica se o admin esta logado.
    Checa o cookie de sessao no request.
    """
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        return False
    return verify_session_token(token)


def require_admin(request: Request):
    """
    Middleware que protege rotas administrativas.
    Se o admin nao estiver logado, redireciona para o login.

    Uso:
        @app.get("/admin/algo")
        async def rota_protegida(request: Request):
            require_admin(request)  # Protege a rota
            ...
    """
    if not is_admin_logged_in(request):
        raise HTTPException(
            status_code=303,
            headers={"Location": "/admin/login"}
        )


def login_response(redirect_url: str = "/admin") -> RedirectResponse:
    """
    Cria uma resposta de login bem-sucedido.
    Define o cookie de sessao e redireciona para o admin.
    """
    response = RedirectResponse(url=redirect_url, status_code=303)

    # Define o cookie de sessao
    response.set_cookie(
        key=SESSION_COOKIE,
        value=create_session_token(),
        max_age=SESSION_EXPIRY,
        httponly=True,      # JavaScript nao pode acessar (seguranca)
        samesite="lax"      # Permite navegacao normal entre paginas
    )

    return response


def logout_response(redirect_url: str = "/admin/login") -> RedirectResponse:
    """
    Cria uma resposta de logout.
    Remove o cookie de sessao e redireciona para o login.
    """
    response = RedirectResponse(url=redirect_url, status_code=303)

    # Remove o cookie de sessao
    response.delete_cookie(key=SESSION_COOKIE)

    return response
