from datetime import date
from flask import request

from ..services.erros import DadosInvalidos


def corpo_json() -> dict:
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        raise DadosInvalidos("Envie um corpo JSON (objeto).")
    return dados


def filtro_bool(nome: str) -> bool | None:
    """Lê ?nome=true|false. Ausente ou vazio devolve None (sem filtro)."""
    bruto = (request.args.get(nome) or "").strip().lower()
    if not bruto:
        return None
    if bruto in ("true", "1", "sim"):
        return True
    if bruto in ("false", "0", "nao", "não"):
        return False
    raise DadosInvalidos(f"O parâmetro '{nome}' deve ser true ou false.")

def filtro_data(nome: str) -> date | None:
    """Lê ?nome=AAAA-MM-DD. Ausente ou vazio devolve None (sem filtro)."""
    bruto = (request.args.get(nome) or "").strip()
    if not bruto:
        return None
    try:
        return date.fromisoformat(bruto)
    except ValueError:
        raise DadosInvalidos(
            "Dados inválidos.", {nome: ["Data inválida. Use AAAA-MM-DD."]}
        ) from None


def filtro_periodo() -> tuple[date | None, date | None]:
    """?de=...&ate=... já validados (a data inicial não pode passar da final)."""
    de, ate = filtro_data("de"), filtro_data("ate")
    if de and ate and de > ate:
        raise DadosInvalidos(
            "Dados inválidos.", {"de": ["A data inicial não pode ser depois da data final."]}
        )
    return de, ate

def paginacao() -> tuple[int, int]:
    """?pagina=1&por_pagina=20 (máximo 100)."""
    pagina = max(request.args.get("pagina", 1, type=int), 1)
    por_pagina = min(max(request.args.get("por_pagina", 20, type=int), 1), 100)
    return pagina, por_pagina


def pagina_para_dict(resultado, serializar) -> dict:
    return {
        "itens": [serializar(item) for item in resultado.items],
        "total": resultado.total,
        "pagina": resultado.page,
        "por_pagina": resultado.per_page,
        "paginas": resultado.pages,
    }