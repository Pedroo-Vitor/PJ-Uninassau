"""Seed inicial: um usuário de cada perfil, só para desenvolvimento.

Uso (com as migrações já aplicadas):
    python seed.py

Pode ser executado de novo sem duplicar nada. Também completa a linha de perfil
(assistido/aluno/professor) de usuários criados por versões anteriores do seed.
"""
import os

from app import create_app
from app.extensions import db
from app.models.usuario import (
    PERFIL_ALUNO,
    PERFIL_ASSISTIDO,
    PERFIL_GESTAO,
    PERFIL_PROFESSOR,
    Aluno,
    Assistido,
    Professor,
    Usuario,
)

SENHA_PADRAO = os.getenv("SEED_PASSWORD", "Senha@123")

# nome, e-mail, perfil, dados da linha de perfil (Assistido / Aluno / Professor)
USUARIOS = [
    (
        "Maria Assistida", "assistido@sgpj.local", PERFIL_ASSISTIDO,
        {"cpf": "111.444.777-35", "telefone": "(83) 99999-0001"},
    ),
    ("Pedro Aluno", "aluno@sgpj.local", PERFIL_ALUNO, {"matricula": "20260001", "periodo": 6}),
    ("Ana Professora", "professor@sgpj.local", PERFIL_PROFESSOR, {"matricula": "P0001"}),
    ("Carlos Coordenador", "gestao@sgpj.local", PERFIL_GESTAO, {}),
]

MODELO_DO_PERFIL = {
    PERFIL_ASSISTIDO: Assistido,
    PERFIL_ALUNO: Aluno,
    PERFIL_PROFESSOR: Professor,
}


def seed_usuarios():
    criados = 0
    for nome, email, perfil, dados_perfil in USUARIOS:
        usuario = db.session.scalar(db.select(Usuario).filter_by(email=email))
        if usuario is None:
            usuario = Usuario(nome=nome, email=email, perfil=perfil, primeiro_acesso=False)
            usuario.set_senha(SENHA_PADRAO)
            db.session.add(usuario)
            db.session.flush()  # gera o id usado na linha de perfil
            criados += 1
        modelo = MODELO_DO_PERFIL.get(perfil)
        if modelo is not None and db.session.scalar(
            db.select(modelo).filter_by(usuario_id=usuario.id)
        ) is None:
            db.session.add(modelo(usuario_id=usuario.id, **dados_perfil))
    db.session.commit()
    return criados


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        criados = seed_usuarios()
        print(f"{criados} usuário(s) criado(s). Senha padrão: {SENHA_PADRAO}")
        for _, email, perfil, _dados in USUARIOS:
            print(f"  {perfil:<10} {email}")