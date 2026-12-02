import { Box } from '@mui/material'
import { ESTADOS_ATIVIDADE } from '../utils/situacao'

// bloco: faixa de largura total (tela de detalhe). Sem bloco: selo pequeno (cartões).
export default function ChipAtividade({ chave, bloco = false }) {
  const estilo = ESTADOS_ATIVIDADE[chave] ?? ESTADOS_ATIVIDADE.no_prazo
  return (
    <Box
      component="span"
      sx={{
        display: bloco ? 'block' : 'inline-block',
        textAlign: bloco ? 'center' : 'left',
        border: `1px solid ${estilo.cor}`, // COR da borda do selo
        color: estilo.cor, // COR do texto do selo
        bgcolor: estilo.fundo, // COR de fundo do selo
        fontSize: bloco ? 16 : 12, // TAMANHO DA FONTE do selo
        fontWeight: 700,
        px: 1,
        py: bloco ? 1 : 0.25,
      }}
    >
      • {estilo.rotulo}
    </Box>
  )
}