import { Link as RouterLink } from 'react-router-dom'
import { Box, Link } from '@mui/material'
import { cores } from '../theme'

export default function VoltarLink({ para, children = 'Voltar' }) {
  return (
    <Box sx={{ borderBottom: `1px solid ${cores.cinzaBorda}`, pb: 1.5, mb: 2 }}>
      <Link
        component={RouterLink}
        to={para}
        underline="none"
        sx={{
          color: cores.vermelho, // COR do link "← Voltar"
          fontSize: 14, // TAMANHO DA FONTE do link "← Voltar"
          fontWeight: 500,
        }}
      >
        ← {children}
      </Link>
    </Box>
  )
}