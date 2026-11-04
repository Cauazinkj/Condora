import os
import sys
from urllib.parse import urlsplit, urlunsplit

from dotenv import dotenv_values

sys.path.insert(0, os.path.dirname(__file__))

# Settings e engine são criados no import de `app`, então o ambiente de teste
# precisa ser definido aqui, antes de qualquer teste importar a aplicação.


def _env(chave: str) -> str | None:
    return os.environ.get(chave) or dotenv_values(".env").get(chave)


def _url_banco_de_teste() -> str:
    explicita = os.environ.get("TEST_DATABASE_URL")
    if explicita:
        return explicita
    url = _env("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL não definida: rode os testes via docker compose ou configure o .env")
    base, _, nome = url.rpartition("/")
    return url if nome.endswith("_test") else f"{base}/{nome}_test"


def _url_redis_de_teste() -> str:
    partes = urlsplit(_env("REDIS_URL") or "redis://localhost:6379")
    return urlunsplit(partes._replace(path="/15"))


os.environ["DATABASE_URL"] = _url_banco_de_teste()
os.environ["REDIS_URL"] = _url_redis_de_teste()
os.environ["DEBUG"] = "false"
