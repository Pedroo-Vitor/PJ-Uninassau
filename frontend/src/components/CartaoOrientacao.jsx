import { Link as RouterLink } from 'react-router-dom'
import { Box, Link, Typography } from '@mui/material'
import { cores } from '../theme'
import { dataBr, horaBr } from '../utils/formatar'
import { limitarLinhas } from '../utils/estilos'
import { usePortal } from '../auth/usePortal'

export default function CartaoOrientacao({ orientacao: o }) {
  const { base } = usePortal()
  return (
    <Box sx={{ border: `1px solid ${cores.cinzaBorda}`, bgcolor: cores.branco, p: 1.5, mb: 2 }}>
      <Typography sx={{ fontSize: 17, fontWeight: 700, color: '#000', mb: 0.75 }}>
        {o.titulo ?? 'Orientação'}
      </Typography>
      <Typography sx={{ fontSize: 14, color: '#000', mb: 1, ...limitarLinhas(4) }}>{o.texto}</Typography>
      <Typography sx={{ fontSize: 11, color: cores.cinzaTexto }}>
        {dataBr(o.criado_em)} às {horaBr(o.criado_em)} • {o.professor?.nome ?? '—'}
      </Typography>
      <Typography sx={{ fontSize: 11, color: cores.cinzaTexto }}>
        Caso: {o.caso.titulo} - {o.caso.assistido?.nome}
      </Typography>
      <Box sx={{ textAlign: 'right', mt: 1 }}>
        <Link
          component={RouterLink}
          to={`${base}/casos/${o.caso_id}/orientacoes/${o.id}`}
          underline="none"
          sx={{ color: cores.vermelho, fontSize: 12 }}
        >
          Ver detalhes da orientação →
        </Link>
      </Box>
    </Box>
  )
}