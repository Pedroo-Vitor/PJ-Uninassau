import { Box, Button } from '@mui/material'

// CANCELAR (vermelho) + ação principal (azul), lado a lado, como no design.
export default function BotoesFormulario({ rotulo, rotuloEnviando, enviando, onCancelar }) {
  return (
    <Box sx={{ display: 'flex', gap: 2 }}>
      <Button
        fullWidth
        variant="contained"
        color="secondary" // COR do botão CANCELAR (vermelho do tema)
        onClick={onCancelar}
        sx={{ minHeight: 52, fontSize: 18 /* TAMANHO DA FONTE dos botões do formulário */ }}
      >
        Cancelar
      </Button>
      <Button fullWidth type="submit" variant="contained" disabled={enviando} sx={{ minHeight: 52, fontSize: 18 }}>
        {enviando ? rotuloEnviando : rotulo}
      </Button>
    </Box>
  )
}