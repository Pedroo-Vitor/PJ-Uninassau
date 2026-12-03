import { Box, Typography } from '@mui/material'
import { cores } from '../theme'

// Barras horizontais simples (sem biblioteca de gráficos).
// itens: [{ rotulo, valor, cor? }]. A maior barra ocupa a largura toda.
export default function GraficoBarras({ itens, titulo, vazio = 'Sem dados para exibir.' }) {
  const maior = Math.max(1, ...itens.map((i) => i.valor))
  const resumo = itens.map((i) => `${i.rotulo}: ${i.valor}`).join(', ')
  return (
    <Box
      role="img"
      aria-label={`${titulo}. ${resumo}`}
      sx={{ border: `1px solid ${cores.cinzaBorda}`, bgcolor: cores.branco, px: 2, py: 1.5, mb: 3 }}
    >
      {itens.length === 0 && <Typography sx={{ fontSize: 13, color: cores.cinzaTexto }}>{vazio}</Typography>}
      {itens.map((item) => (
        <Box
          key={item.rotulo}
          sx={{ display: 'grid', gridTemplateColumns: '108px 1fr 28px', alignItems: 'center', gap: 1, py: 0.6 }}
        >
          <Typography noWrap sx={{ fontSize: 13 /* TAMANHO DA FONTE dos rótulos */, color: '#000' }}>
            {item.rotulo}
          </Typography>
          <Box sx={{ height: 14, bgcolor: cores.azulClaro /* COR do trilho */ }}>
            <Box sx={{ height: '100%', width: `${(item.valor / maior) * 100}%`, bgcolor: item.cor ?? cores.azul }} />
          </Box>
          <Typography sx={{ fontSize: 13, fontWeight: 700, color: '#000', textAlign: 'right' }}>{item.valor}</Typography>
        </Box>
      ))}
    </Box>
  )
}