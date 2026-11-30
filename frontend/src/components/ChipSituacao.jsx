import { Box } from '@mui/material'
import { SITUACOES } from '../utils/situacao'

export default function ChipSituacao({ situacao }) {
  const estilo = SITUACOES[situacao] ?? SITUACOES.pendente
  return (
    <Box
      component="span"
      sx={{
        display: 'inline-block',
        border: `1px solid ${estilo.cor}`, // COR da borda do selo (definida em utils/situacao.js)
        color: estilo.cor, // COR do texto do selo
        bgcolor: estilo.fundo, // COR de fundo do selo
        fontSize: 12, // TAMANHO DA FONTE do selo de situação
        fontWeight: 700,
        px: 1,
        py: 0.25,
      }}
    >
      • {estilo.rotulo}
    </Box>
  )
}