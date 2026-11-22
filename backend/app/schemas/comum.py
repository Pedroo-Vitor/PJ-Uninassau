"""Base dos schemas, campos e validadores reutilizáveis."""
from marshmallow import Schema, fields, pre_load, validate

from .documentos import cpf_valido, formatar_cpf, normalizar_telefone, somente_digitos

NOME = validate.Length(min=3, max=120, error="O nome deve ter entre 3 e 120 caracteres.")
EMAIL = validate.Length(max=120, error="O e-mail deve ter no máximo 120 caracteres.")
SENHA = validate.Length(min=8, max=128, error="A senha deve ter entre 8 e 128 caracteres.")


class BaseSchema(Schema):
    """Tira os espaços das pontas dos textos (menos a senha) antes de validar."""

    SEM_TRIM = {"senha"}

    @pre_load
    def _aparar_textos(self, dados, **kwargs):
        if not isinstance(dados, dict):
            return dados
        return {
            chave: valor.strip()
            if isinstance(valor, str) and chave not in self.SEM_TRIM
            else valor
            for chave, valor in dados.items()
        }


class CPF(fields.String):
    """Aceita com ou sem pontuação; guarda sempre como 000.000.000-00 (cabe em varchar(14))."""

    default_error_messages = {"cpf_invalido": "CPF inválido."}

    def _deserialize(self, value, attr, data, **kwargs):
        texto = super()._deserialize(value, attr, data, **kwargs)
        digitos = somente_digitos(texto)
        if not cpf_valido(digitos):
            raise self.make_error("cpf_invalido")
        return formatar_cpf(digitos)


class Telefone(fields.String):
    """DDD + número. Texto vazio vira None (limpa o telefone)."""

    default_error_messages = {
        "telefone_invalido": "Telefone inválido. Use DDD + número, por exemplo (83) 99999-0000."
    }

    def _deserialize(self, value, attr, data, **kwargs):
        texto = super()._deserialize(value, attr, data, **kwargs)
        if texto == "":
            return None
        formatado = normalizar_telefone(texto)
        if formatado is None:
            raise self.make_error("telefone_invalido")
        return formatado