from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId

from models.db import get_db


def _agora():
    return datetime.now(timezone.utc)


def _formatar(doc):
    if doc:
        doc["id"] = str(doc["_id"])
    return doc


def listar_missoes():
    return [_formatar(d) for d in get_db().missoes.find().sort("criado_em", -1)]


def buscar_missao(missao_id):
    try:
        return _formatar(get_db().missoes.find_one({"_id": ObjectId(missao_id)}))
    except InvalidId:
        return None


def criar_missao(dados, autor_id, autor_nome, imagem=None):
    agora = _agora()
    doc = {
        **dados,
        "autor_id": autor_id,
        "autor_nome": autor_nome,
        "imagem": imagem,
        "criado_em": agora,
        "atualizado_em": agora,
    }
    return str(get_db().missoes.insert_one(doc).inserted_id)


def atualizar_missao(missao_id, dados, imagem=None):
    campos = {**dados, "atualizado_em": _agora()}
    if imagem:
        campos["imagem"] = imagem
    get_db().missoes.update_one({"_id": ObjectId(missao_id)}, {"$set": campos})


def excluir_missao(missao_id):
    get_db().missoes.delete_one({"_id": ObjectId(missao_id)})
