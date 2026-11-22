"""Normalização e validação de CPF e telefone. Funções puras, sem Flask."""
import re


def somente_digitos(valor: str) -> str:
    return re.sub(r"\D", "", valor or "")


def cpf_valido(digitos: str) -> bool:
    """Confere o tamanho, rejeita sequências repetidas e testa os dois dígitos verificadores."""
    if len(digitos) != 11 or digitos == digitos[0] * 11:
        return False
    for tamanho in (9, 10):
        pesos = range(tamanho + 1, 1, -1)
        soma = sum(int(d) * p for d, p in zip(digitos[:tamanho], pesos))
        if (soma * 10) % 11 % 10 != int(digitos[tamanho]):
            return False
    return True


def formatar_cpf(digitos: str) -> str:
    return f"{digitos[:3]}.{digitos[3:6]}.{digitos[6:9]}-{digitos[9:]}"


def normalizar_telefone(valor: str) -> str | None:
    """Aceita DDD + número (10 ou 11 dígitos, com ou sem +55).

    Devolve '(83) 99999-0000' ou None se for inválido.
    """
    d = somente_digitos(valor)
    if len(d) in (12, 13) and d.startswith("55"):
        d = d[2:]
    if len(d) not in (10, 11) or d[0] == "0":
        return None
    if len(d) == 11:
        return f"({d[:2]}) {d[2:7]}-{d[7:]}" if d[2] == "9" else None
    return f"({d[:2]}) {d[2:6]}-{d[6:]}"