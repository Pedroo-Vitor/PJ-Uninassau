import { useState } from 'react'
import { Box, Button, IconButton, Menu, MenuItem, Typography } from '@mui/material'
import CloseOutlined from '@mui/icons-material/CloseOutlined'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import { cores } from '../theme'

// "Adicionar Destinatário +" do design (tela Criar Evento).
// alunos: [{id, nome}] do caso; valor: ids escolhidos; multiplo: false = só um (atividade).
export default function SeletorDestinatarios({ alunos, valor, onChange, multiplo = true, erro }) {
  const [ancora, setAncora] = useState(null)
  const disponiveis = alunos.filter((a) => !valor.includes(a.id))
  const escolhidos = alunos.filter((a) => valor.includes(a.id))

  function escolher(id) {
    onChange(multiplo ? [...valor, id] : [id])
    setAncora(null)
  }

  return (
    <Box sx={{ mb: 2.5 }}>
      <Typography sx={{ fontSize: 16, fontWeight: 700, color: '#000', mb: 0.75 }}>
        {multiplo ? 'Destinatários' : 'Destinatário'}
      </Typography>
      <Button
        fullWidth
        variant="contained"
        disabled={alunos.length === 0 || (multiplo && disponiveis.length === 0)}
        onClick={(e) => setAncora(e.currentTarget)}
        sx={{ minHeight: 36, borderRadius: '6px', fontSize: 15, textTransform: 'none', mb: 1 }}
      >
        {!multiplo && escolhidos.length ? 'Trocar destinatário' : 'Adicionar destinatário +'}
      </Button>
      <Menu anchorEl={ancora} open={Boolean(ancora)} onClose={() => setAncora(null)}>
        {(multiplo ? disponiveis : alunos).map((a) => (
          <MenuItem key={a.id} onClick={() => escolher(a.id)} selected={valor.includes(a.id)}>
            {a.nome}
          </MenuItem>
        ))}
      </Menu>

      <Box
        sx={{
          border: `1px solid ${erro ? cores.vermelho : cores.cinzaBorda}`,
          borderRadius: '12px',
          bgcolor: cores.branco,
          px: 1.5,
          py: 1,
        }}
      >
        {alunos.length === 0 && (
          <Typography sx={{ fontSize: 13, color: cores.cinzaTexto }}>
            Nenhum aluno vinculado a este caso. Peça à gestão para vincular.
          </Typography>
        )}
        {alunos.length > 0 && escolhidos.length === 0 && (
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.75 }}>
            <PersonOutlined sx={{ fontSize: 18, color: cores.azul }} />
            <Typography sx={{ fontSize: 13, color: '#000' }}>nenhum destinatário adicionado.</Typography>
          </Box>
        )}
        {escolhidos.map((a) => (
          <Box key={a.id} sx={{ display: 'flex', alignItems: 'center', gap: 0.75 }}>
            <PersonOutlined sx={{ fontSize: 18, color: cores.azul }} />
            <Typography sx={{ fontSize: 14, color: cores.azul, flex: 1 }}>{a.nome}</Typography>
            <IconButton
              aria-label={`Remover ${a.nome}`}
              size="small"
              onClick={() => onChange(valor.filter((id) => id !== a.id))}
              sx={{ color: cores.vermelho }}
            >
              <CloseOutlined fontSize="small" />
            </IconButton>
          </Box>
        ))}
      </Box>
      {erro && <Typography sx={{ color: cores.vermelho, fontSize: 12, mt: 0.5 }}>{erro}</Typography>}
    </Box>
  )
}