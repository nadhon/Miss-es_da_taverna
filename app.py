import os
import uuid
from functools import wraps

from flask import (Flask, abort, flash, redirect, render_template, request,
                   session, url_for)
from PIL import Image, ImageEnhance, ImageFilter, ImageOps, UnidentifiedImageError

from config import Config
from models import missoes, usuarios
from models.db import init_db

app = Flask(__name__)
app.config.from_object(Config)
init_db(app)
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


# ---------- helpers ----------

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "usuario_id" not in session:
            flash("Entre na taverna antes de seguir, aventureiro.", "aviso")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


def aplicar_efeito_procurado(img):
    """Transforma a imagem em um desenho de cartaz de procurado."""
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA")
        fundo = Image.new("RGBA", img.size, (233, 215, 167, 255))
        img = Image.alpha_composite(fundo, img)

    img = ImageOps.exif_transpose(img).convert("L")
    img = ImageOps.autocontrast(img, cutoff=2)
    img = img.filter(ImageFilter.MedianFilter(3))

    bordas = ImageOps.invert(img.filter(ImageFilter.FIND_EDGES))
    img = Image.blend(img, bordas, 0.15)
    img = ImageEnhance.Contrast(img).enhance(1.4)

    return ImageOps.colorize(img, black="#2b1a0c", white="#f1e2b8", mid="#9a7a4c")


def salvar_imagem(arquivo):
    """Recebe qualquer imagem, aplica o efeito de procurado e salva como JPEG."""
    if not arquivo or not arquivo.filename:
        return None
    try:
        img = Image.open(arquivo.stream)
        img.load()
    except (UnidentifiedImageError, OSError):
        raise ValueError("O arquivo enviado não é uma imagem válida.")

    img = aplicar_efeito_procurado(img)
    nome = f"{uuid.uuid4().hex}.jpg"
    img.save(os.path.join(app.config["UPLOAD_FOLDER"], nome), "JPEG", quality=90)
    return nome


def remover_imagem(nome):
    if nome:
        caminho = os.path.join(app.config["UPLOAD_FOLDER"], nome)
        if os.path.exists(caminho):
            os.remove(caminho)


def _dados_formulario():
    dados = {
        "titulo": request.form.get("titulo", "").strip(),
        "descricao": request.form.get("descricao", "").strip(),
        "recompensa": request.form.get("recompensa", "").strip(),
    }
    if not all(dados.values()):
        return dados, "Preencha título, descrição e recompensa."
    return dados, None


def _carregar_missao(missao_id, somente_dono=False):
    missao = missoes.buscar_missao(missao_id)
    if not missao:
        abort(404)
    if somente_dono and missao["autor_id"] != session.get("usuario_id"):
        abort(403)
    return missao


# ---------- autenticação ----------

@app.route("/")
def index():
    if "usuario_id" in session:
        return redirect(url_for("quadro"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        senha = request.form.get("senha", "")
        usuario = usuarios.autenticar(nome, senha)
        if usuario:
            session["usuario_id"] = str(usuario["_id"])
            session["usuario_nome"] = usuario["nome"]
            return redirect(url_for("quadro"))
        flash("Nome de jogador ou palavra-chave incorretos.", "erro")
    return render_template("login.html")


@app.route("/cadastro", methods=["POST"])
def cadastro():
    nome = request.form.get("nome", "").strip()
    senha = request.form.get("senha", "")
    if len(nome) < 3 or len(senha) < 6:
        flash("O nome precisa ter 3+ letras e a palavra-chave 6+ caracteres.", "erro")
        return redirect(url_for("login"))
    usuario_id = usuarios.criar_usuario(nome, senha)
    if not usuario_id:
        flash("Esse nome de jogador já está em uso.", "erro")
        return redirect(url_for("login"))
    session["usuario_id"] = usuario_id
    session["usuario_nome"] = nome
    flash(f"Bem-vindo à guilda, {nome}!", "sucesso")
    return redirect(url_for("quadro"))


@app.route("/sair")
def sair():
    session.clear()
    return redirect(url_for("login"))


# ---------- missões ----------

@app.route("/quadro")
@login_required
def quadro():
    return render_template("quadro.html", missoes=missoes.listar_missoes())


@app.route("/missoes/nova", methods=["GET", "POST"])
@login_required
def nova_missao():
    if request.method == "POST":
        dados, erro = _dados_formulario()
        if erro:
            flash(erro, "erro")
            return render_template("missao_form.html", missao=None, valores=request.form)
        try:
            imagem = salvar_imagem(request.files.get("imagem"))
        except ValueError as e:
            flash(str(e), "erro")
            return render_template("missao_form.html", missao=None, valores=request.form)
        missoes.criar_missao(dados, session["usuario_id"], session["usuario_nome"], imagem)
        flash("Cartaz pendurado no quadro!", "sucesso")
        return redirect(url_for("quadro"))
    return render_template("missao_form.html", missao=None, valores={})


@app.route("/missoes/<missao_id>")
@login_required
def detalhe_missao(missao_id):
    missao = _carregar_missao(missao_id)
    return render_template("missao_detalhe.html", missao=missao)


@app.route("/missoes/<missao_id>/editar", methods=["GET", "POST"])
@login_required
def editar_missao(missao_id):
    missao = _carregar_missao(missao_id, somente_dono=True)
    if request.method == "POST":
        dados, erro = _dados_formulario()
        if erro:
            flash(erro, "erro")
            return render_template("missao_form.html", missao=missao, valores=request.form)
        try:
            nova_imagem = salvar_imagem(request.files.get("imagem"))
        except ValueError as e:
            flash(str(e), "erro")
            return render_template("missao_form.html", missao=missao, valores=request.form)
        if nova_imagem:
            remover_imagem(missao.get("imagem"))
        missoes.atualizar_missao(missao_id, dados, nova_imagem)
        flash("Cartaz atualizado.", "sucesso")
        return redirect(url_for("detalhe_missao", missao_id=missao_id))
    return render_template("missao_form.html", missao=missao, valores=missao)


@app.route("/missoes/<missao_id>/excluir", methods=["POST"])
@login_required
def excluir_missao(missao_id):
    missao = _carregar_missao(missao_id, somente_dono=True)
    remover_imagem(missao.get("imagem"))
    missoes.excluir_missao(missao_id)
    flash("Cartaz rasgado do quadro.", "sucesso")
    return redirect(url_for("quadro"))


@app.errorhandler(413)
def arquivo_grande(_):
    flash("Imagem maior que 2 MB. Envie um arquivo menor.", "erro")
    return redirect(request.referrer or url_for("quadro"))


if __name__ == "__main__":
    app.run(debug=True)