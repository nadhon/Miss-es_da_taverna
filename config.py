import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "troque-esta-chave-em-producao")
    MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
    MONGO_DB = os.environ.get("MONGO_DB", "guilda_taverna")
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "img", "uploads")
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024  # 2 MB
    EXTENSOES_PERMITIDAS = {"png", "jpg", "jpeg", "webp"}
