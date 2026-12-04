from flask import current_app
from pymongo import MongoClient, DESCENDING


def init_db(app):
    client = MongoClient(app.config["MONGO_URI"])
    db = client[app.config["MONGO_DB"]]
    db.usuarios.create_index("nome", unique=True)
    db.missoes.create_index([("criado_em", DESCENDING)])
    app.extensions["db"] = db


def get_db():
    return current_app.extensions["db"]
