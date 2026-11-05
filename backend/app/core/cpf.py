"""Máscara de CPF para listagens (D-15)."""
import re


def mask_cpf(cpf: str) -> str:
    digitos = re.sub(r"\D", "", cpf)
    ultimos = digitos[-2:] if len(digitos) >= 2 else digitos.rjust(2, "*")
    return f"***.***.***-{ultimos}"
