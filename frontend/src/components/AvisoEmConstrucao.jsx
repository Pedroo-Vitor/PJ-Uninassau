import { Box, Typography } from '@mui/material'
import { cores } from '../theme'

export default function AvisoEmConstrucao({ titulo }) {
  return (
    <Box sx={{ bgcolor: cores.fundoInfo, border: `1px solid ${cores.cinzaBorda}`, borderRadius: '8px', p: 2 }}>
      <Typography sx={{ fontWeight: 700, color: cores.azul, mb: 0.5 }}>{titulo}</Typography>
      <Typography sx={{ color: cores.cinzaTexto, fontSize: 13 }}>
        Esta tela está em construção e ficará disponível nas próximas etapas.
      </Typography>
    </Box>
  )
}