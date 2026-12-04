from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError
from werkzeug.security import generate_password_hash, check_password_hash

from models.db import get_db


def criar_usuario(nome, senha):
    doc = {
        "nome": nome,
        "senha_hash": generate_password_hash(senha),
        "criado_em": datetime.now(timezone.utc),
    }
    try:
        resultado = get_db().usuarios.insert_one(doc)
    except DuplicateKeyError:
        return None
    return str(resultado.inserted_id)


def autenticar(nome, senha):
    usuario = get_db().usuarios.find_one({"nome": nome})
    if usuario and check_password_hash(usuario["senha_hash"], senha):
        return usuario
    return None
