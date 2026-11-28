import { useEffect, useState } from 'react'
import { Button, Stack, Typography } from '@mui/material'
import MobileFrame from './components/MobileFrame'
import api from './api/client'

export default function App() {
  const [status, setStatus] = useState('verificando...')

  useEffect(() => {
    api.get('/health')
      .then((res) => setStatus(`API respondeu: ${res.data.status}`))
      .catch((err) => setStatus(`Falha: ${err.message}`))
  }, [])

  return (
    <MobileFrame>
      <Stack spacing={2} sx={{ p: 2 }}>
        <Typography variant="h5">SGPJ</Typography>
        <Typography>{status}</Typography>
        <Button variant="contained">Botão de teste</Button>
      </Stack>
    </MobileFrame>
  )
}