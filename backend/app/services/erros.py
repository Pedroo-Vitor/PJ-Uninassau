"""Exceções de regra de negócio.

As rotas não precisam capturá-las: o handler registrado em routes/__init__.py
converte cada uma em JSON com o status HTTP correspondente.
"""


class ErroNegocio(Exception):
    status = 400

    def __init__(self, mensagem: str, detalhes: dict | None = None):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.detalhes = detalhes


class DadosInvalidos(ErroNegocio):
    status = 400


class Proibido(ErroNegocio):
    status = 403


class NaoEncontrado(ErroNegocio):
    status = 404


class Conflito(ErroNegocio):
    status = 409