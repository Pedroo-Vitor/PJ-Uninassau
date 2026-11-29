import { useState } from 'react'
import { Link as RouterLink, Navigate } from 'react-router-dom'
import {
  Alert,
  Box,
  Button,
  Divider,
  FormControlLabel,
  Link,
  Radio,
  RadioGroup,
  Typography,
} from '@mui/material'
import { useAuth } from '../auth/useAuth'
import { homeDoPerfil } from '../auth/perfis'
import LayoutAuth from '../components/LayoutAuth'
import CampoTexto from '../components/CampoTexto'
import { TituloTela } from '../components/AuthPartes'
import { cores } from '../theme'

// valor = perfil gravado no banco; rotulo = texto mostrado na tela.
const PERFIS_LOGIN = [
  { valor: 'assistido', rotulo: 'Pessoa atendida' },
  { valor: 'aluno', rotulo: 'Aluno' },
  { valor: 'professor', rotulo: 'Professor' },
  { valor: 'gestao', rotulo: 'Gestão' },
]

export default function Login() {
  const { user, login } = useAuth()
  const [identificador, setIdentificador] = useState('')
  const [senha, setSenha] = useState('')
  const [perfil, setPerfil] = useState('assistido')
  const [erro, setErro] = useState('')
  const [enviando, setEnviando] = useState(false)

  if (user) return <Navigate to={homeDoPerfil(user.perfil)} replace />

  async function enviar(evento) {
    evento.preventDefault()
    setErro('')
    if (!identificador.trim() || !senha) {
      setErro('Informe matrícula ou CPF e a senha.')
      return
    }
    setEnviando(true)
    try {
      await login(identificador.trim(), senha, perfil) // ao logar, o redirecionamento acima assume
    } catch (err) {
      setErro(err.response?.data?.erro ?? 'Não foi possível entrar. Tente novamente.')
      setEnviando(false)
    }
  }

  return (
    <LayoutAuth>
      <Box component="form" noValidate onSubmit={enviar}>
        <TituloTela
          titulo="Acessar sua conta"
          subtitulo="Informe seu usuário e senha para acessar o sistema"
        />

        {erro && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {erro}
          </Alert>
        )}

        <CampoTexto
          rotulo="Matrícula ou CPF"
          placeholder="Digite sua matrícula ou CPF"
          autoComplete="username"
          value={identificador}
          onChange={(e) => setIdentificador(e.target.value)}
        />
        <CampoTexto
          rotulo="Senha"
          type="password"
          placeholder="********"
          autoComplete="current-password"
          value={senha}
          onChange={(e) => setSenha(e.target.value)}
        />

        <Link
          component={RouterLink}
          to="/esqueceu-senha"
          underline="none"
          sx={{
            display: 'block',
            color: cores.vermelho, // COR do link "Esqueceu a senha?"
            fontSize: 14, // TAMANHO DA FONTE do link "Esqueceu a senha?"
            fontWeight: 700,
            mb: 2,
          }}
        >
          Esqueceu a senha?
        </Link>
        <Link
          component={RouterLink}
          to="/primeiro-acesso"
          underline="none"
          sx={{
            display: 'block',
            color: cores.azul, // COR do link "Primeiro Acesso? Ative sua conta"
            fontSize: 14, // TAMANHO DA FONTE do link "Primeiro Acesso? Ative sua conta"
            fontWeight: 700,
            mb: 2.5,
          }}
        >
          Primeiro Acesso? Ative sua conta
        </Link>

        <Button type="submit" variant="contained" fullWidth disabled={enviando}>
          {enviando ? 'Entrando...' : 'Entrar'}
        </Button>

        <Divider sx={{ my: 3 }} />

        <Typography
          component="h2"
          sx={{
            color: cores.azul, // COR do título "Selecione seu perfil"
            fontSize: 20, // TAMANHO DA FONTE do título "Selecione seu perfil"
            fontWeight: 700,
            mb: 1.5,
          }}
        >
          Selecione seu perfil
        </Typography>
        <RadioGroup
          aria-label="Perfil de acesso"
          value={perfil}
          onChange={(e) => setPerfil(e.target.value)}
          sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 1.5 }}
        >
          {PERFIS_LOGIN.map(({ valor, rotulo }) => {
            const ativo = perfil === valor
            return (
              <FormControlLabel
                key={valor}
                value={valor}
                label={rotulo}
                control={<Radio size="small" sx={{ p: 0, mr: 1.25, color: cores.azul }} />}
                sx={{
                  m: 0,
                  px: 1.5,
                  py: 1,
                  borderRadius: '10px',
                  // COR do traçado e do fundo do perfil (selecionado x não selecionado):
                  border: `1px solid ${ativo ? cores.azul : cores.cinzaBorda}`,
                  bgcolor: ativo ? cores.azulClaro : cores.branco,
                  '& .MuiFormControlLabel-label': {
                    color: cores.azul, // COR do nome do perfil
                    fontSize: 13, // TAMANHO DA FONTE do nome do perfil
                    fontWeight: 600,
                  },
                }}
              />
            )
          })}
        </RadioGroup>
      </Box>
    </LayoutAuth>
  )
}