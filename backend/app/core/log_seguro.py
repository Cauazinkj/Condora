"""Tira CPF, senha e JWT de linhas de log antes de elas saírem (D-15, spec data-protection)."""
import logging
import re

_CPF = re.compile(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}")
_SEGREDO = re.compile(
    r"(?i)(senha_hash|password|senha)(\s*[:=]\s*['\"]?)([^'\"\s,}]+)"
)
_JWT = re.compile(r"eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+")
_BEARER = re.compile(r"(?i)(bearer\s+)\S+")

_instalado = False


def redigir(texto: str) -> str:
    texto = _JWT.sub("[token]", texto)
    texto = _BEARER.sub(r"\1[token]", texto)
    texto = _SEGREDO.sub(r"\1\2[redigido]", texto)
    texto = _CPF.sub("***.***.***-**", texto)
    return texto


def instalar() -> None:
    global _instalado
    if _instalado:
        return
    fabrica_original = logging.getLogRecordFactory()

    def fabrica(*args, **kwargs):
        registro = fabrica_original(*args, **kwargs)
        try:
            mensagem = registro.getMessage()
        except Exception:
            return registro
        limpa = redigir(mensagem)
        if limpa != mensagem:
            registro.msg = limpa
            registro.args = ()
        return registro

    logging.setLogRecordFactory(fabrica)
    _instalado = True
