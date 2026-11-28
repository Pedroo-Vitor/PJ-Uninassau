import { Button, Stack, Typography } from '@mui/material'
import { useAuth } from '../auth/useAuth'

export default function Home({ titulo }) {
  const { user, logout } = useAuth()

  return (
    <Stack spacing={2} sx={{ p: 2 }}>
      <Typography variant="h5">Home: {titulo}</Typography>
      <Typography>
        Olá, {user.nome} ({user.perfil})
      </Typography>
      <Button variant="outlined" onClick={logout}>
        Sair
      </Button>
    </Stack>
  )
}