export const HOME_POR_PERFIL = {
  assistido: '/assistido',
  aluno: '/aluno',
  professor: '/professor',
  gestao: '/gestao',
}

export function homeDoPerfil(perfil) {
  return HOME_POR_PERFIL[perfil] ?? '/login'
}

// Texto do selo amarelo do cabeçalho ("Portal do Aluno"...).
export const NOME_PORTAL = {
  assistido: 'Portal da Pessoa atendida',
  aluno: 'Portal do Aluno',
  professor: 'Portal do Professor',
  gestao: 'Portal da Gestão',
}