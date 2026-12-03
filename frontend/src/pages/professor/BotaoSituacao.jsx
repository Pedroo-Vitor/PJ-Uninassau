import { Link as RouterLink } from 'react-router-dom'
import { Button, Typography } from '@mui/material'
import { cores } from '../../theme'

// Fim da Visão Geral do professor. Caso encerrado: só a gestão reabre.
export default function BotaoSituacao({ caso, para }) {
  if (caso.situacao === 'encerrado') {
    return (
      <Typography sx={{ fontSize: 12, color: cores.cinzaTexto, bgcolor: cores.fundoInfo, borderRadius: '6px', p: 1 }}>
        Caso encerrado. Para reabri-lo, fale com a gestão do NPJ.
      </Typography>
    )
  }
  return (
    <Button
      component={RouterLink}
      to={para}
      fullWidth
      variant="contained"
      sx={{ minHeight: 48, borderRadius: '10px', fontSize: 18 /* TAMANHO DA FONTE do botão ALTERAR A SITUAÇÃO */ }}
    >
      Alterar a situação do caso
    </Button>
  )
}