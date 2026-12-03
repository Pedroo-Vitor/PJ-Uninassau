import { Alert, Box, Typography } from '@mui/material'
import { cores } from '../../theme'

// Exibida uma única vez, logo após o cadastro (o backend não guarda a senha em texto).
export default function SenhaProvisoria({ titulo, texto, senha }) {
  return (
    <Box sx={{ border: `1px solid ${cores.cinzaBorda}`, bgcolor: cores.branco, p: 2, mb: 3 }}>
      <Typography component="h2" sx={{ color: cores.azul, fontSize: 22, fontWeight: 700, mb: 1 }}>{titulo}</Typography>
      <Typography sx={{ fontSize: 14, color: '#000', mb: 2 }}>{texto}</Typography>
      {senha ? (
        <>
          <Typography sx={{ fontSize: 13, color: cores.cinzaTexto }}>Senha provisória</Typography>
          <Typography sx={{ fontSize: 24, fontWeight: 700, fontFamily: 'monospace', color: cores.azul, mb: 1.5, userSelect: 'all' }}>
            {senha}
          </Typography>
          <Alert severity="warning">Anote e entregue agora: esta senha não aparece de novo.</Alert>
        </>
      ) : (
        <Alert severity="info">A senha informada no cadastro já está valendo.</Alert>
      )}
    </Box>
  )
}