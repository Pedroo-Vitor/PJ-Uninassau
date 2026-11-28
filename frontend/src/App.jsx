import { Button, Stack, Typography } from '@mui/material'
import MobileFrame from './components/MobileFrame'
import { useAuth } from './auth/useAuth'

export default function App() {
  const { user, carregando, login, logout } = useAuth()

  return (
    <MobileFrame>
      <Stack spacing={2} sx={{ p: 2 }}>
        <Typography variant="h5">Teste do AuthContext</Typography>
        <Typography>
          {carregando
            ? 'Carregando sessão...'
            : user
              ? `Logado: ${user.nome} (${user.perfil})`
              : 'Sem sessão'}
        </Typography>
        <Button variant="contained" onClick={() => login('aluno@sgpj.local', 'Senha@123')}>
          Entrar como aluno
        </Button>
        <Button variant="outlined" onClick={logout}>
          Sair
        </Button>
      </Stack>
    </MobileFrame>
  )
}