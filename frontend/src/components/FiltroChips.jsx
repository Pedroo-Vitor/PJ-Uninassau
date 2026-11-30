import { Box, Button } from '@mui/material'
import { cores } from '../theme'

// opcoes: [{ valor, rotulo }]. Botões retangulares do design (Todos / Em andamento...).
export default function FiltroChips({ opcoes, valor, onChange }) {
  return (
    <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
      {opcoes.map((opcao) => {
        const ativo = opcao.valor === valor
        return (
          <Button
            key={opcao.valor ?? 'todos'}
            onClick={() => onChange(opcao.valor)}
            variant={ativo ? 'contained' : 'outlined'}
            sx={{
              flex: 1,
              minHeight: 36,
              minWidth: 0,
              px: 1,
              borderRadius: '4px',
              fontSize: 11, // TAMANHO DA FONTE dos botões de filtro
              textTransform: 'none',
              fontWeight: 700,
              color: ativo ? cores.branco : cores.azul, // COR do texto do filtro
              bgcolor: ativo ? cores.azul : cores.branco, // COR de fundo do filtro
              borderColor: cores.cinzaBorda,
              '&:hover': { bgcolor: ativo ? cores.azul : cores.fundo, borderColor: cores.cinzaBorda },
            }}
          >
            {opcao.rotulo}
          </Button>
        )
      })}
    </Box>
  )
}