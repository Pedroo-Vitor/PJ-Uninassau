import os
import uuid
from datetime import datetime

from flask import current_app
from sqlalchemy.orm import joinedload

from ..extensions import db
from ..models.caso import Documento
from ..models.usuario import PERFIL_ASSISTIDO
from . import historico
from .erros import Conflito, DadosInvalidos, NaoEncontrado, Proibido
from .visibilidade import obter_caso_visivel

_DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
_ZIP, _OLE, _RTF = b"PK\x03\x04", b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", b"{\\rtf"

# extensão -> (tipo MIME, assinaturas aceitas no início do arquivo)
TIPOS = {
    ".pdf": ("application/pdf", (b"%PDF",)),
    ".png": ("image/png", (b"\x89PNG\r\n\x1a\n",)),
    ".jpg": ("image/jpeg", (b"\xff\xd8\xff",)),
    ".jpeg": ("image/jpeg", (b"\xff\xd8\xff",)),
    ".docx": (_DOCX, (_ZIP,)),
    ".doc": ("application/msword", (_OLE, _ZIP, _RTF)),  # .doc "de verdade" ou salvo de outro formato
}
MENSAGEM_TIPO = "Tipo de arquivo não permitido. Use PDF, JPG, JPEG, PNG, DOCX ou DOC."


def _pasta() -> str:
    pasta = os.path.abspath(current_app.config["UPLOAD_FOLDER"])
    os.makedirs(pasta, exist_ok=True)
    return pasta


def _caminho_seguro(documento) -> str:
    """Resolve o arquivo dentro de uploads/ e recusa qualquer caminho que escape da pasta."""
    pasta = _pasta()
    caminho = os.path.abspath(os.path.join(pasta, documento.caminho))
    if not caminho.startswith(pasta + os.sep):
        raise NaoEncontrado("Arquivo não encontrado.")
    return caminho


def _apagar(caminho: str) -> None:
    try:
        os.remove(caminho)
    except FileNotFoundError:
        pass


def _nome_exibicao(nome: str) -> str:
    """Nome mostrado ao usuário: sem pastas nem caracteres de controle, até 255 caracteres."""
    bruto = (nome or "").replace("\\", "/").split("/")[-1]
    return "".join(c for c in bruto if c.isprintable()).strip()[:255]


def pode_remover(documento, usuario) -> bool:
    """Só quem enviou, e enquanto o documento ainda está em análise."""
    return documento.enviado_por_id == usuario.id and documento.status == "em_analise"


def listar_documentos(usuario, caso_id):
    caso = obter_caso_visivel(usuario, caso_id)
    return db.session.scalars(
        db.select(Documento)
        .where(Documento.caso_id == caso.id)
        .options(joinedload(Documento.enviado_por))
        .order_by(Documento.criado_em.desc(), Documento.id.desc())
    ).all()


def obter_documento(usuario, caso_id, documento_id) -> Documento:
    caso = obter_caso_visivel(usuario, caso_id)  # 404 se o caso não é visível
    documento = db.session.scalar(
        db.select(Documento).where(Documento.id == documento_id, Documento.caso_id == caso.id)
    )
    if documento is None:
        raise NaoEncontrado("Documento não encontrado.")
    return documento


def caminho_para_download(usuario, caso_id, documento_id):
    documento = obter_documento(usuario, caso_id, documento_id)
    caminho = _caminho_seguro(documento)
    if not os.path.isfile(caminho):
        raise NaoEncontrado("Arquivo não encontrado no servidor.")
    return documento, caminho


def anexar_documento(usuario, caso_id, arquivo) -> Documento:
    caso = obter_caso_visivel(usuario, caso_id)
    if caso.situacao == "encerrado":
        raise Conflito("Caso encerrado: não é possível anexar novos documentos.")
    if arquivo is None or not arquivo.filename:
        raise DadosInvalidos("Dados inválidos.", {"arquivo": ["Selecione um arquivo."]})

    nome = _nome_exibicao(arquivo.filename)
    extensao = os.path.splitext(nome)[1].lower()
    if extensao not in TIPOS:
        raise DadosInvalidos("Dados inválidos.", {"arquivo": [MENSAGEM_TIPO]})
    mime, assinaturas = TIPOS[extensao]

    fluxo = arquivo.stream
    fluxo.seek(0)
    inicio = fluxo.read(8)
    fluxo.seek(0, os.SEEK_END)
    tamanho = fluxo.tell()
    fluxo.seek(0)
    if tamanho == 0:
        raise DadosInvalidos("Dados inválidos.", {"arquivo": ["O arquivo está vazio."]})
    if not any(inicio.startswith(a) for a in assinaturas):
        raise DadosInvalidos(
            "Dados inválidos.", {"arquivo": ["O conteúdo do arquivo não corresponde à extensão."]}
        )

    nome_em_disco = uuid.uuid4().hex + extensao  # nunca usa o nome enviado pelo cliente
    destino = os.path.join(_pasta(), nome_em_disco)
    arquivo.save(destino)

    status = "em_analise" if usuario.perfil == PERFIL_ASSISTIDO else "validado"
    documento = Documento(
        caso_id=caso.id, enviado_por_id=usuario.id, nome_original=nome,
        caminho=nome_em_disco, tipo_mime=mime, tamanho=tamanho, status=status,
        criado_em=datetime.now(),
    )
    try:
        db.session.add(documento)
        db.session.flush()
        historico.registrar(caso.id, usuario.id, "documento_anexado", f"Documento anexado: {nome}")
        db.session.commit()
    except Exception:
        db.session.rollback()
        _apagar(destino)  # não deixa arquivo órfão se o banco recusar
        raise
    return documento


def remover_documento(usuario, caso_id, documento_id) -> None:
    documento = obter_documento(usuario, caso_id, documento_id)
    if not pode_remover(documento, usuario):
        raise Proibido("Só é possível remover um documento seu que ainda está em análise.")
    caminho = _caminho_seguro(documento)
    historico.registrar(
        documento.caso_id, usuario.id, "documento_removido",
        f"Documento removido: {documento.nome_original}",
    )
    db.session.delete(documento)
    db.session.commit()
    _apagar(caminho)  # só depois do commit: se o banco falhar, o arquivo continua existindo