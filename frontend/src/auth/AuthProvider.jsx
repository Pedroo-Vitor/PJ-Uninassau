import { useCallback, useEffect, useMemo, useState } from 'react'
import api, { EVENTO_SESSAO_EXPIRADA, TOKEN_KEY } from '../api/client'
import { AuthContext } from './AuthContext'

export default function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  // Só "carrega" se existir token para validar; sem token já nasce pronto.
  const [carregando, setCarregando] = useState(() => !!localStorage.getItem(TOKEN_KEY))

  // Ao abrir o app: valida o token guardado chamando /auth/me.
  useEffect(() => {
    if (!localStorage.getItem(TOKEN_KEY)) return
    let ativo = true
    api
      .get('/auth/me')
      .then((res) => {
        if (ativo) setUser(res.data.usuario)
      })
      .catch(() => {
        // 401: o interceptor já limpou o token. Erro de rede: mantém o token.
      })
      .finally(() => {
        if (ativo) setCarregando(false)
      })
    return () => {
      ativo = false
    }
  }, [])

  // Sessão expirada em qualquer chamada: derruba o usuário.
  useEffect(() => {
    const aoExpirar = () => setUser(null)
    window.addEventListener(EVENTO_SESSAO_EXPIRADA, aoExpirar)
    return () => window.removeEventListener(EVENTO_SESSAO_EXPIRADA, aoExpirar)
  }, [])

  const login = useCallback(async (identificador, senha, perfil) => {
    const { data } = await api.post('/auth/login', { identificador, senha, perfil })
    localStorage.setItem(TOKEN_KEY, data.access_token)
    setUser(data.usuario)
    return data.usuario
  }, [])

  const logout = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY)
    setUser(null)
  }, [])

  const valor = useMemo(
    () => ({ user, carregando, login, logout }),
    [user, carregando, login, logout],
  )

  return <AuthContext.Provider value={valor}>{children}</AuthContext.Provider>
}