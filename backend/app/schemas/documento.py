from ..models.usuario import PERFIL_GESTAO
from ..services.documento_service import pode_remover
from .caso import NOME_EQUIPE


def documento_para_dict(d, usuario) -> dict:
    quem = d.enviado_por
    if quem is None:
        enviado_por = None
    elif quem.perfil == PERFIL_GESTAO:
        enviado_por = NOME_EQUIPE
    else:
        enviado_por = quem.nome
    return {
        "id": d.id,
        "caso_id": d.caso_id,
        "nome": d.nome_original,
        "tipo_mime": d.tipo_mime,
        "tamanho": d.tamanho,
        "status": d.status,
        "criado_em": d.criado_em.isoformat() if d.criado_em else None,
        "enviado_por": enviado_por,
        "pode_remover": pode_remover(d, usuario),
    }