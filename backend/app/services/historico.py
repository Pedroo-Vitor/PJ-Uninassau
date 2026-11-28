"""Registro central de histórico (RF11 / RN-06).

Toda ação relevante sobre um caso chama registrar(). A função só adiciona o
registro à sessão, sem commit: ele é gravado na mesma transação da ação que o
originou. Se a ação falhar e der rollback, o histórico também não é gravado.
"""
from ..extensions import db
from ..models.caso import Historico

TAM_ACAO = 60
TAM_DESCRICAO = 255


def _cortar(texto: str | None, limite: int) -> str | None:
    """Evita erro de 'Data too long' no MySQL, que recusa textos acima do limite."""
    if texto is None or len(texto) <= limite:
        return texto
    return texto[: limite - 3] + "..."


def registrar(
    caso_id: int | None, usuario_id: int, acao: str, descricao: str | None = None
) -> Historico:
    """Adiciona um registro de histórico à sessão atual.

    - caso_id pode ser None para ações que não pertencem a um caso.
    - Quem chama é responsável pelo db.session.commit().
    """
    registro = Historico(
        caso_id=caso_id,
        usuario_id=usuario_id,
        acao=_cortar(acao, TAM_ACAO),
        descricao=_cortar(descricao, TAM_DESCRICAO),
    )
    db.session.add(registro)
    return registro