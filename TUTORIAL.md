# Tutorial - Catálogo Web

## Estrutura do Projeto

```
catalogo_web/
├── main.py              # Servidor FastAPI (rotas e middleware)
├── database.py          # Conexão MySQL com pooling
├── requirements.txt     # Dependências Python
├── railway.toml         # Configuração para deploy
├── .env.example         # Exemplo de variáveis de ambiente
├── templates/
│   ├── base.html        # Layout base (reutilizado por todas as páginas)
│   ├── index.html       # Página inicial (categorias)
│   ├── produtos.html    # Lista de produtos por categoria
│   ├── produto_detalhe.html  # Detalhe do produto
│   └── busca.html       # Resultados de busca
└── static/
    ├── style.css        # CSS responsivo mobile-first
    ├── favicon.png      # Ícone do site
    └── no-image.svg     # Imagem padrão quando não há foto
```

---

## Rodar Localmente

### 1. Instalar MySQL (se não tiver)

Baixe e instale o MySQL:
- Windows: https://dev.mysql.com/downloads/installer/

### 2. Criar banco de dados

Abra o MySQL e execute:
```sql
CREATE DATABASE catalogo CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3. Configurar variáveis de ambiente

Copie o arquivo `.env.example` para `.env` e edite:
```
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=sua_senha
MYSQL_DATABASE=catalogo
```

### 4. Instalar dependências

```bash
cd catalogo_web
pip install -r requirements.txt
```

### 5. Rodar o servidor

```bash
python main.py
```

### 6. Acessar

Abra o navegador em: http://localhost:8000

---

## Deploy no Railway

### 1. Criar conta no Railway

Acesse: https://railway.app

### 2. Criar novo projeto

1. Clique em "New Project"
2. Escolha "Deploy from GitHub repo" ou "Empty Project"

### 3. Adicionar MySQL

1. Clique em "New" → "Database" → "MySQL"
2. Railway cria o banco automaticamente
3. As variáveis de ambiente são configuradas automaticamente

### 4. Fazer deploy do código

**Opção A - Via GitHub:**
1. Suba o código para um repositório GitHub
2. Conecte o repositório no Railway
3. Deploy automático a cada push

**Opção B - Via CLI:**
```bash
npm install -g @railway/cli
railway login
railway init
railway up
```

### 5. Obter URL pública

Após o deploy, Railway fornece uma URL tipo:
`https://seu-catalogo.up.railway.app`

---

## Adicionar Produtos (Temporário)

Enquanto não há painel admin, use o MySQL diretamente:

```sql
-- Adicionar categoria
INSERT INTO categorias (nome, imagem_url) VALUES ('Lanches', 'https://i.ibb.co/xxx/lanches.jpg');

-- Adicionar produto
INSERT INTO produtos (nome, descricao, preco, categoria_id, imagem_url)
VALUES ('X-Burguer', 'Hambúrguer com queijo', 15.90, 1, 'https://i.ibb.co/xxx/xburguer.jpg');
```

---

## Personalização por Cliente

### Mudar cores

Edite as variáveis no início do `style.css`:

```css
:root {
    --cor-primaria: #007bff;      /* Cor principal */
    --cor-primaria-hover: #0056b3;
    --cor-whatsapp: #25D366;
    /* ... outras cores */
}
```

### Adicionar WhatsApp

No `main.py`, passe o número do WhatsApp para os templates:

```python
return templates.TemplateResponse(
    "index.html",
    {
        "request": request,
        "categorias": categorias,
        "whatsapp": "5511999999999"  # Número com código do país
    }
)
```

### Mudar logo

Substitua o texto no `base.html` ou adicione uma imagem:

```html
<a href="/" class="logo">
    <img src="/static/logo.png" alt="Minha Loja" height="40">
</a>
```

---

## Otimizações Implementadas

### Performance
- **GZIP Compression:** Reduz tamanho das respostas em ~70%
- **Cache Headers:** Arquivos estáticos ficam em cache por 1 ano
- **Connection Pooling:** Reutiliza conexões com o banco
- **Lazy Loading:** Imagens carregam sob demanda

### Responsividade
- **Mobile-First:** CSS pensado primeiro para celular
- **Grid Responsivo:** 2 colunas (mobile) → 5 colunas (desktop)
- **Touch-Friendly:** Botões e links com tamanho adequado

### SEO
- **Meta Tags:** Título, descrição, viewport
- **Semântica:** HTML5 semântico (header, main, article, etc.)
- **URLs Limpas:** /categoria/1, /produto/5

### UX
- **Skeleton Loading:** Mostra placeholder enquanto carrega
- **Estado Vazio:** Mensagens amigáveis quando não há dados
- **Busca:** Campo de busca no header
- **WhatsApp:** Botão flutuante para contato

---

## Custos

| Serviço | Custo |
|---------|-------|
| Railway (Hobby) | ~R$ 28/mês |
| ImgBB | Grátis |
| **Total** | **~R$ 28/mês** |
