export const HOME_POR_PERFIL = {
  assistido: '/assistido',
  aluno: '/aluno',
  professor: '/professor',
  gestao: '/gestao',
}

export function homeDoPerfil(perfil) {
  return HOME_POR_PERFIL[perfil] ?? '/login'
}