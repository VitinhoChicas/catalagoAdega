# Como Atualizar o Sistema - Catalogo Adega

## Links Importantes

| O que | Link |
|-------|------|
| Site | https://catalagoadega-production.up.railway.app |
| Admin | https://catalagoadega-production.up.railway.app/admin |
| GitHub | https://github.com/VitinhoChicas/catalagoAdega |
| Railway | https://railway.app |

---

## 1. Fazer Alteracoes no Codigo

### Abrir o projeto
Os arquivos estao em:
```
C:\Users\Victor\Desktop\EstoqueComandaCatalago\catalogo_web
```

### Principais arquivos para editar

| Arquivo | O que faz |
|---------|-----------|
| `static/style.css` | Cores, fontes, tamanhos |
| `templates/index.html` | Pagina inicial |
| `templates/base.html` | Layout de todas as paginas |
| `templates/sobre.html` | Pagina Sobre Nos |
| `templates/sistema.html` | Pagina Sistema |
| `templates/produto_detalhe.html` | Pagina do produto |
| `main.py` | Rotas e logica do servidor |

---

## 2. Testar Localmente (Opcional)

Antes de enviar para o servidor, voce pode testar no seu computador:

```bash
cd C:\Users\Victor\Desktop\EstoqueComandaCatalago\catalogo_web
python main.py
```

Acesse: http://localhost:8000

---

## 3. Enviar Alteracoes para o Servidor

### Passo 1: Abrir o terminal na pasta do projeto
```bash
cd C:\Users\Victor\Desktop\EstoqueComandaCatalago\catalogo_web
```

### Passo 2: Ver o que foi alterado
```bash
git status
```

### Passo 3: Adicionar as alteracoes
```bash
git add .
```

### Passo 4: Criar um commit (salvar alteracao)
```bash
git commit -m "Descricao do que voce alterou"
```

Exemplo:
```bash
git commit -m "Mudei a cor do botao para verde"
```

### Passo 5: Enviar para o GitHub
```bash
git push
```

### Passo 6: Aguardar o deploy
- O Railway detecta automaticamente o push
- Acesse https://railway.app para ver o status
- Quando aparecer "Success", o site esta atualizado!

---

## 4. Resumo Rapido (Copie e Cole)

Depois de fazer qualquer alteracao, rode esses comandos:

```bash
cd C:\Users\Victor\Desktop\EstoqueComandaCatalago\catalogo_web
git add .
git commit -m "Atualizacao do sistema"
git push
```

---

## 5. Gerenciar Produtos (Admin)

1. Acesse: https://catalagoadega-production.up.railway.app/admin
2. Senha: `admin123`
3. La voce pode:
   - Adicionar/editar categorias
   - Adicionar/editar produtos
   - Adicionar/editar adicionais
   - Fazer upload de imagens

---

## 6. Alterar Cores do Site

Abra o arquivo `static/style.css` e edite as variaveis no inicio:

```css
:root {
    --cor-primaria: #E3A045;        /* Dourado principal */
    --cor-primaria-hover: #F4C06A;  /* Dourado claro (hover) */
    --cor-primaria-escura: #C97A1F; /* Dourado escuro */
    --bg-principal: #000000;        /* Fundo preto */
    --bg-card: #111111;             /* Fundo dos cards */
}
```

---

## 7. Alterar Informacoes de Contato

### WhatsApp e Instagram (pagina inicial)
Arquivo: `templates/index.html`

Procure por `hero-social` e altere os links:
```html
<a href="https://wa.me/5519975398989" ...>  <!-- WhatsApp -->
<a href="https://www.instagram.com/adega_do_chefin00/" ...>  <!-- Instagram -->
```

### Pagina Sobre Nos
Arquivo: `templates/sobre.html`

---

## 8. Alterar Logo

1. Coloque a nova imagem na pasta `static/`
2. Renomeie para `Logo2.png` (substituindo a antiga)
3. Ou edite o arquivo `templates/index.html` e mude o nome do arquivo

---

## 9. Variaveis de Ambiente (Railway)

Se precisar alterar senhas ou chaves:

1. Acesse https://railway.app
2. Clique no projeto `catalagoAdega`
3. Va em "Variables"
4. Edite as variaveis:
   - `ADMIN_PASSWORD` - Senha do admin
   - `IMGBB_API_KEY` - Chave para upload de imagens
   - `MYSQL_*` - Configuracoes do banco (nao mexer)

---

## 10. Problemas Comuns

### Site nao atualiza depois do push
- Verifique se o deploy terminou no Railway
- Limpe o cache do navegador (Ctrl + Shift + Delete)
- Abra em aba anonima (Ctrl + Shift + N)

### Erro no deploy
- Acesse o Railway e clique em "Deployments"
- Clique no deploy com erro para ver os logs
- Corrija o erro no codigo e faca push novamente

### Esqueci a senha do admin
- Acesse Railway > Variables
- Veja ou altere `ADMIN_PASSWORD`

---

## Estrutura do Projeto

```
catalogo_web/
├── main.py              # Servidor principal
├── admin.py             # Rotas do admin
├── database.py          # Conexao com banco
├── auth.py              # Autenticacao
├── static/
│   ├── style.css        # Estilos do site
│   ├── Logo2.png        # Logo principal
│   └── favicon.png      # Icone da aba
└── templates/
    ├── base.html        # Layout base
    ├── index.html       # Pagina inicial
    ├── produtos.html    # Lista de produtos
    ├── produto_detalhe.html
    ├── carrinho.html
    ├── sobre.html
    ├── sistema.html
    └── admin/           # Paginas do admin
```

---

## Contato para Suporte

Desenvolvido por: **Jean Lucas Alecrim - VJTech Solutions**
WhatsApp: (17) 99625-4979
Instagram: @vjtech_solutions
