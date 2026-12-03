import { Box, Typography } from '@mui/material'
import { cores } from '../theme'

// Cartão de número do painel: ícone + rótulo em cima, valor grande centralizado.
export default function CartaoNumero({ icone: Icone, rotulo, valor, sx }) {
  return (
    <Box sx={{ border: `1px solid ${cores.cinzaBorda}`, borderRadius: '12px', bgcolor: cores.branco, p: 1.5, ...sx }}>
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.75 }}>
        <Icone sx={{ fontSize: 18, color: cores.azul }} />
        <Typography sx={{ fontSize: 12 /* TAMANHO DA FONTE do rótulo */, color: '#000' }}>{rotulo}</Typography>
      </Box>
      <Typography sx={{ fontSize: 26 /* TAMANHO DA FONTE do número */, fontWeight: 700, color: '#000', textAlign: 'center' }}>
        {valor ?? '—'}
      </Typography>
    </Box>
  )
}