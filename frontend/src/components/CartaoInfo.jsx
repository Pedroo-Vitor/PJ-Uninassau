import { Box, Typography } from '@mui/material'
import { cores } from '../theme'

// Caixa com borda arredondada: ícone + rótulo e o valor embaixo (Data, Horário, Caso...).
// destaque: rótulo grande e em negrito (blocos "Descrição", "Participantes").
export default function CartaoInfo({ icone: Icone, rotulo, destaque = false, children, sx }) {
  return (
    <Box
      sx={{
        border: `1px solid ${cores.cinzaBorda}`, // COR da borda dos cartões
        borderRadius: '12px',
        bgcolor: cores.branco,
        p: 1.5,
        ...sx,
      }}
    >
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.75, mb: 0.75 }}>
        {Icone && <Icone sx={{ fontSize: destaque ? 20 : 18, color: cores.azul }} />}
        <Typography
          sx={{
            color: cores.azul, // COR do rótulo dos cartões
            fontSize: destaque ? 16 : 13, // TAMANHO DA FONTE do rótulo dos cartões
            fontWeight: destaque ? 700 : 500,
          }}
        >
          {rotulo}
        </Typography>
      </Box>
      <Typography
        component="div"
        sx={{ color: '#000', /* COR do valor */ fontSize: 13 /* TAMANHO DA FONTE do valor */, whiteSpace: 'pre-line' }}
      >
        {children}
      </Typography>
    </Box>
  )
}