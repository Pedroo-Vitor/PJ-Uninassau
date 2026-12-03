import { Link as RouterLink } from 'react-router-dom'
import { Box, Link, Typography } from '@mui/material'
import { cores } from '../theme'
import { dataBr } from '../utils/formatar'
import { usePortal } from '../auth/usePortal'

// Destaque para o que está perto: hoje, amanhã ou nos próximos 7 dias.
function rotuloProximidade(evento) {
  const dias = evento.dias_restantes
  if (evento.concluido || dias < 0 || dias > 7) return null
  if (dias === 0) return 'Hoje'
  if (dias === 1) return 'Amanhã'
  return `Em ${dias} dias`
}

export default function CartaoEvento({ evento: e }) {
  const proximidade = rotuloProximidade(e)
  const { base } = usePortal()
  return (
    <Box
      sx={{
        border: `1px solid ${cores.cinzaBorda}`,
        borderLeft: proximidade ? `4px solid ${cores.vermelho}` : `1px solid ${cores.cinzaBorda}`, // COR do destaque
        bgcolor: cores.branco,
        p: 1.5,
        mb: 2,
      }}
    >
      {proximidade && (
        <Typography sx={{ fontSize: 11, fontWeight: 700, color: cores.vermelho, mb: 0.5 }}>
          {proximidade}
        </Typography>
      )}
      <Typography sx={{ fontSize: 17, fontWeight: 700, color: '#000', mb: 0.5 }}>{e.titulo}</Typography>
      <Typography sx={{ fontSize: 12, color: cores.azul, fontWeight: 600, mb: 0.5 }}>
        Data: {dataBr(e.data)}
        {e.hora ? ` às ${e.hora}h` : ''}
      </Typography>
      {e.local && <Typography sx={{ fontSize: 13, color: '#000', mb: 0.5 }}>Local: {e.local}</Typography>}
      {e.observacao && (
        <Typography sx={{ fontSize: 12, color: cores.vermelho, fontStyle: 'italic', mb: 0.5 }}>
          OBS: {e.observacao}
        </Typography>
      )}
      <Typography sx={{ fontSize: 11, color: cores.cinzaTexto }}>
        Caso: {e.caso.titulo} - {e.caso.assistido?.nome}
      </Typography>
      {e.atividade_id && (
        <Box sx={{ textAlign: 'right', mt: 1 }}>
          <Link
            component={RouterLink}
            to={`${base}/casos/${e.caso_id}/atividades/${e.atividade_id}`}
            underline="none"
            sx={{ color: cores.vermelho, fontSize: 12 }}
          >
            Ver atividade →
          </Link>
        </Box>
      )}
    </Box>
  )
}