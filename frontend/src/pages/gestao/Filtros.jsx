import { Box, Button, MenuItem, TextField } from '@mui/material'
import { cores } from '../../theme'
import CampoForm from '../../components/CampoForm'

// Caixa dos filtros (Casos e Atendimentos) com LIMPAR e FILTRAR no fim.
export function CaixaFiltros({ children, onLimpar, onFiltrar }) {
  return (
    <Box
      component="form"
      noValidate
      onSubmit={(e) => {
        e.preventDefault()
        onFiltrar()
      }}
      sx={{ border: `1px solid ${cores.cinzaBorda}`, bgcolor: cores.branco, p: 2, mb: 2 }}
    >
      {children}
      <Box sx={{ display: 'flex', gap: 2 }}>
        <Button fullWidth variant="contained" color="secondary" onClick={onLimpar} sx={{ minHeight: 48 }}>
          Limpar
        </Button>
        <Button fullWidth type="submit" variant="contained" sx={{ minHeight: 48 }}>
          Filtrar
        </Button>
      </Box>
    </Box>
  )
}

// De / Até lado a lado (input de data do navegador).
export function CampoPeriodo({ icone, de, ate, onDe, onAte, erro }) {
  return (
    <CampoForm rotulo="Período" icone={icone} erro={erro}>
      <Box sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 1.5 }}>
        <TextField type="date" label="De" value={de} onChange={(e) => onDe(e.target.value)}
          slotProps={{ inputLabel: { shrink: true } }} />
        <TextField type="date" label="Até" value={ate} onChange={(e) => onAte(e.target.value)}
          slotProps={{ inputLabel: { shrink: true } }} />
      </Box>
    </CampoForm>
  )
}

// Select com a opção "Todos" (valor '') no topo. opcoes: [{ valor, rotulo }]
export function SelectFiltro({ rotulo, icone, todos, opcoes, valor, onChange }) {
  return (
    <CampoForm rotulo={rotulo} icone={icone}>
      <TextField select value={valor} onChange={(e) => onChange(e.target.value)}>
        <MenuItem value="">{todos}</MenuItem>
        {opcoes.map((o) => (
          <MenuItem key={o.valor} value={o.valor}>{o.rotulo}</MenuItem>
        ))}
      </TextField>
    </CampoForm>
  )
}