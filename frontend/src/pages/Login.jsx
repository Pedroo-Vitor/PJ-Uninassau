import { useState } from 'react'
import { Navigate } from 'react-router-dom'
import { Alert, Button, Stack, TextField, Typography } from '@mui/material'
import { useAuth } from '../auth/useAuth'
import { homeDoPerfil } from '../auth/perfis'

export default function Login() {
  const { user, login } = useAuth()
  const [email, setEmail] = useState('')
  const [senha, setSenha] = useState('')
  const [erro, setErro] = useState('')
  const [enviando, setEnviando] = useState(false)

  if (user) return <Navigate to={homeDoPerfil(user.perfil)} replace />

  async function enviar(evento) {
    evento.preventDefault()
    setErro('')
    setEnviando(true)
    try {
      await login(email, senha) // ao logar, o redirecionamento acima assume
    } catch (err) {
      setErro(err.response?.data?.erro ?? 'Não foi possível entrar. Tente novamente.')
      setEnviando(false)
    }
  }

  return (
    <Stack component="form" spacing={2} onSubmit={enviar} sx={{ p: 3, my: 'auto' }}>
      <Typography variant="h5">Entrar</Typography>
      {erro && <Alert severity="error">{erro}</Alert>}
      <TextField
        label="E-mail"
        type="email"
        autoComplete="username"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        required
      />
      <TextField
        label="Senha"
        type="password"
        autoComplete="current-password"
        value={senha}
        onChange={(e) => setSenha(e.target.value)}
        required
      />
      <Button type="submit" variant="contained" disabled={enviando}>
        {enviando ? 'Entrando...' : 'Entrar'}
      </Button>
    </Stack>
  )
}