import { Box, IconButton, Typography } from '@mui/material'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import CloseOutlined from '@mui/icons-material/CloseOutlined'
import { cores } from '../../theme'

// Pessoa em cartão (Cadastros e Vínculos): avatar amarelo, nome, linha de detalhe.
// onRemover: mostra o "X" vermelho. acao: elemento à direita (ex.: Radio/Checkbox).
export default function LinhaPessoa({ nome, detalhe, onRemover, acao, selecionada = false, onClick }) {
  return (
    <Box
      onClick={onClick}
      {...(onClick && {
        role: 'button',
        tabIndex: 0,
        'aria-pressed': selecionada,
        onKeyDown: (e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault()
            onClick()
          }
        },
      })}
      sx={{
        display: 'flex', alignItems: 'center', gap: 1.5, px: 1.5, py: 1.25, mb: 1.5,
        border: `1px solid ${selecionada ? cores.azul : cores.cinzaBorda}`,
        borderRadius: '12px',
        bgcolor: selecionada ? cores.azulClaro : cores.branco,
        cursor: onClick ? 'pointer' : 'default',
      }}
    >
      <Box sx={{ width: 40, height: 40, flexShrink: 0, borderRadius: '50%', bgcolor: cores.amarelo, display: 'grid', placeItems: 'center' }}>
        <PersonOutlined sx={{ color: cores.azul }} />
      </Box>
      <Box sx={{ flex: 1, minWidth: 0 }}>
        <Typography noWrap sx={{ fontSize: 15, fontWeight: 600, color: '#000' }}>{nome}</Typography>
        {detalhe && <Typography noWrap sx={{ fontSize: 12, color: cores.cinzaTexto }}>{detalhe}</Typography>}
      </Box>
      {onRemover && (
        <IconButton
          aria-label={`Remover ${nome}`}
          onClick={onRemover}
          size="small"
          sx={{ border: `1px solid ${cores.vermelho}`, color: cores.vermelho }}
        >
          <CloseOutlined fontSize="small" />
        </IconButton>
      )}
      {acao}
    </Box>
  )
}