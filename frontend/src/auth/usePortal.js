import { useAuth } from './useAuth'
import { homeDoPerfil } from './perfis'

export function usePortal() {
  const { user } = useAuth()
  return {
    base: homeDoPerfil(user.perfil),
    eAssistido: user.perfil === 'assistido',
    eProfessor: user.perfil === 'professor',
    eGestao: user.perfil === 'gestao',
  }
}