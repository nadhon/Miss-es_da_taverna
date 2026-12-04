# Missões da Taverna

Site de quadro de avisos no estilo Velho Oeste (inspirado no The West). Os jogadores criam conta, pendurem **cartazes de procurado** com missões e podem ver as missões de todo mundo. Cada missão pode ter uma arte.

---

## 1. Tecnologias

| Parte | Tecnologia | Para que serve |
|---|---|---|
| Servidor web | Flask (Python) | Recebe as requisições, cria as páginas e controla o login |
| Banco de dados | MongoDB | Guarda usuários e missões |
| Driver do banco | PyMongo | Biblioteca que conecta o Python ao MongoDB |
| Imagens | Pillow | Lê e salva as artes enviadas |
| Visual | HTML, CSS, Google Fonts (Rye e Cinzel) | Telas, cartazes e tema |

---

## 2. Estrutura do projeto

```
guilda-aventureiros/
├── app.py                  # rotas (telas e ações), login, upload de imagem
├── config.py               # configurações: endereço do MongoDB, pasta de uploads, limites
├── requirements.txt        # dependências do Python
├── models/
│   ├── db.py               # conexão com o MongoDB e criação dos índices
│   ├── usuarios.py         # cadastro e autenticação de jogadores
│   └── missoes.py          # criar, listar, buscar, editar e excluir missões
├── templates/              # páginas HTML
│   ├── base.html           # moldura comum (topo, menu, mensagens)
│   ├── login.html          # tela de login e cadastro
│   ├── quadro.html         # quadro com todos os cartazes
│   ├── missao_form.html    # formulário de criar e editar
│   ├── missao_detalhe.html # cartaz aberto em destaque
│   └── _cartaz.html        # desenho do cartaz (usado pelo quadro)
└── static/
    ├── css/theme-west.css  # visual: madeira, pergaminho, cartaz
    └── img/uploads/        # artes enviadas
```

---

## 3. Como instalar e rodar

### Pré-requisitos
- **Python 3.10 ou mais novo** (https://www.python.org/downloads/). No Windows, marque "Add python.exe to PATH" na instalação.
- **MongoDB Community Server** (https://www.mongodb.com/try/download/community), rodando na porta `27017`.

### Passo a passo (Windows, PowerShell)

```powershell
# 1. Libera scripts para o seu usuário (só precisa fazer uma vez)
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned

# 2. Entre na pasta do projeto e crie o ambiente virtual
cd "C:\caminho\para\Missões_da_taverna"
py -m venv venv
venv\Scripts\activate

# 3. Instale as dependências
py -m pip install -r requirements.txt

# 4. Inicie o servidor
py app.py
```

Abra **http://127.0.0.1:5000** no navegador.

> **Atenção:** o projeto usa a biblioteca **Pillow** para processar as imagens das missões. Ela já está no `requirements.txt`. Se aparecer `No module named 'PIL'`, rode `py -m pip install pillow` com o `(venv)` ativo.

### Passo a passo (Linux / macOS)

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

### Verificar se o MongoDB está rodando

No PowerShell:

```powershell
Test-NetConnection 127.0.0.1 -Port 27017
```

Se aparecer `TcpTestSucceeded : True`, o banco está pronto. Se aparecer `False`, inicie o serviço com `Start-Service MongoDB` (PowerShell como administrador).

### Variáveis de ambiente (opcionais)

| Variável | Padrão | O que faz |
|---|---|---|
| `SECRET_KEY` | valor de exemplo | Chave que protege as sessões de login. Troque antes de publicar |
| `MONGO_URI` | `mongodb://localhost:27017` | Endereço do MongoDB |
| `MONGO_DB` | `guilda_taverna` | Nome do banco de dados |

---

## 4. Como usar o site

### 4.1 Criar conta
Na tela inicial, role até **REGISTRO GRÁTIS!** e preencha:
- **Nome de jogador**: mínimo de 3 letras. Não pode repetir outro jogador.
- **Palavra-chave**: mínimo de 6 caracteres.

Clique em **CRIAR CONTA**. Você já entra logado.

### 4.2 Entrar
Na caixa da direita, preencha **Nome de jogador** e **Palavra-chave** e clique em **LOGIN**. Se errar, aparece a mensagem de dados incorretos.

### 4.3 Quadro de avisos
Depois de entrar, você vê o **Quadro de Avisos** com todas as missões de todos os jogadores, da mais nova para a mais antiga. Cada cartaz mostra título, descrição, recompensa, arte e quem assinou. Clique em **Ver cartaz** para abrir o cartaz em destaque.

### 4.4 Criar missão (pendurar cartaz)
Clique em **Nova missão** no topo. Preencha:
- **Nome do alvo / título da missão**: até 80 caracteres.
- **Descrição do crime / da missão**: até 1000 caracteres.
- **Recompensa**: texto livre, por exemplo `500 dólares` ou `3 caixas de whisky`. Até 60 caracteres.
- **Arte do cartaz** (opcional, mas recomendada): qualquer imagem comum (png, jpg, webp, gif, bmp...), até 2 MB.

Clique em **PENDURAR CARTAZ**. A missão aparece no quadro para todos.

Título, descrição e recompensa são obrigatórios. A arte é opcional.

### 4.5 Ver cartaz
Ao clicar em **Ver cartaz**, você vê o cartaz em tamanho maior. Qualquer jogador logado pode abrir qualquer cartaz.

### 4.6 Editar missão
Só o autor pode editar. Abra o seu cartaz e clique em **Editar**. Mude o que quiser e clique em **SALVAR**.
- Se não enviar uma nova arte, a arte atual é mantida.
- Se enviar uma nova arte, a antiga é apagada do servidor e a nova entra no lugar.

### 4.7 Excluir missão
Só o autor pode excluir. Abra o seu cartaz, clique em **Excluir** e confirme. A missão some do quadro e a arte é apagada do servidor.

### 4.8 Sair
Clique em **Sair** no topo. Você volta para a tela de login.

### Regras de permissão

| Ação | Quem pode |
|---|---|
| Ver o quadro e os cartazes | Qualquer jogador logado |
| Criar missão | Qualquer jogador logado |
| Editar ou excluir missão | Só o autor daquela missão |
| Ver a tela de login | Qualquer pessoa |

As regras são checadas no servidor. Mesmo que alguém tente acessar a URL de edição de outra pessoa, o sistema responde com erro 403 (acesso negado).

---

## 5. MongoDB: o que ele faz no projeto

O MongoDB é o banco onde ficam **todos os dados que precisam sobreviver quando o servidor reinicia**: contas de jogadores e missões. Ele guarda os dados em **coleções** (equivalentes às tabelas de um banco comum) e cada item é um **documento** no formato JSON.

### 5.1 As coleções

**`usuarios`**

```json
{
  "_id": "ObjectId gerado automaticamente",
  "nome": "Cláudio",
  "senha_hash": "scrypt:32768:8:1$...",
  "criado_em": "2026-12-03T19:00:00Z"
}
```

A senha **nunca** é salva em texto puro. O campo `senha_hash` guarda um resumo criptografado gerado pelo `werkzeug`.

**`missoes`**

```json
{
  "_id": "ObjectId gerado automaticamente",
  "titulo": "Bandido do Rio Seco",
  "descricao": "Roubou três carroças perto do forte.",
  "recompensa": "500 dólares",
  "autor_id": "id do jogador que criou",
  "autor_nome": "Cláudio",
  "imagem": "3f9a...c1.png",
  "criado_em": "2026-12-03T19:10:00Z",
  "atualizado_em": "2026-12-03T19:10:00Z"
}
```

O campo `imagem` guarda só o **nome do arquivo**. A imagem em si fica na pasta `static/img/uploads/`.

O campo `autor_id` é o que liga cada missão ao jogador que a criou. É ele que decide quem pode editar e excluir.

### 5.2 Onde o MongoDB aparece no código

| Arquivo | O que faz com o MongoDB |
|---|---|
| `config.py` | Guarda o endereço (`MONGO_URI`) e o nome do banco (`MONGO_DB`) |
| `models/db.py` | Abre a conexão com o banco na inicialização e cria os **índices** |
| `models/usuarios.py` | Insere novos jogadores e busca jogadores para o login |
| `models/missoes.py` | Insere, lista, busca, atualiza e apaga missões |
| `app.py` | Chama as funções dos models a cada tela ou ação do usuário |

### 5.3 O que cada operação faz

| Operação do MongoDB | Onde é usada | O que acontece |
|---|---|---|
| `create_index("nome", unique=True)` | `init_db` (ao iniciar) | Impede dois jogadores com o mesmo nome |
| `create_index("criado_em")` | `init_db` (ao iniciar) | Deixa a listagem do quadro mais rápida |
| `insert_one` (usuário) | `criar_usuario` | Cria a conta ao se cadastrar |
| `find_one({"nome": ...})` | `autenticar` | Busca o jogador no login |
| `insert_one` (missão) | `criar_missao` | Salva o cartaz novo |
| `find().sort("criado_em", -1)` | `listar_missoes` | Lista o quadro, do mais novo para o mais antigo |
| `find_one({"_id": ...})` | `buscar_missao` | Abre um cartaz específico |
| `update_one` com `$set` | `atualizar_missao` | Altera só os campos enviados na edição |
| `delete_one` | `excluir_missao` | Remove a missão do quadro |

### 5.4 Como ver os dados direto no banco

Com o MongoDB rodando, abra o **mongosh** (instalado junto com o MongoDB ou separado) e rode:

```javascript
use guilda_taverna
db.usuarios.find().pretty()     // lista os jogadores (senhas aparecem só como hash)
db.missoes.find().pretty()      // lista os cartazes
db.missoes.countDocuments()     // quantas missões existem
```

Para apagar tudo e começar do zero (cuidado, isso remove todos os dados):

```javascript
use guilda_taverna
db.dropDatabase()
```

Você também pode usar o **MongoDB Compass**, uma interface gráfica para ver as coleções e os documentos.

---

## 6. Problemas comuns

| Mensagem | Causa | Solução |
|---|---|---|
| `Python não foi encontrado` | Python não instalado ou sem PATH | Reinstale marcando "Add python.exe to PATH" e use `py` no lugar de `python` |
| `não pode ser carregado porque a execução de scripts foi desabilitada` | Política do PowerShell | `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` |
| `No module named 'flask'` | Dependências não instaladas ou venv não ativo | Ative o `(venv)` e rode `py -m pip install -r requirements.txt` |
| `No module named 'PIL'` | Pillow não instalado no venv | Ative o `(venv)` e rode `py -m pip install pillow` (ou `-r requirements.txt`) |
| `WinError 10061` / `ServerSelectionTimeoutError` | MongoDB parado | `Start-Service MongoDB` ou rode o `mongod` manualmente |
| `Imagem maior que 2 MB` | Arquivo grande demais | Reduza o tamanho da imagem |
| `O arquivo enviado não é uma imagem válida` | Arquivo com extensão de imagem mas conteúdo diferente | Use outra imagem |
| `Esse nome de jogador já está em uso` | Nome repetido | Escolha outro nome |