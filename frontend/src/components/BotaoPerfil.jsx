import { useState } from 'react'
import { Box, Divider, IconButton, Menu, MenuItem, Typography } from '@mui/material'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import { cores } from '../theme'
import { useAuth } from '../auth/useAuth'

// Ícone amarelo do cabeçalho. Abre um menu simples: nome, perfil e Sair.
export default function BotaoPerfil() {
  const { user, logout } = useAuth()
  const [ancora, setAncora] = useState(null)

  return (
    <>
      <IconButton
        aria-label="Meu perfil"
        onClick={(e) => setAncora(e.currentTarget)}
        sx={{
          width: 56, // TAMANHO do círculo do perfil
          height: 56,
          bgcolor: cores.amarelo, // COR do círculo do perfil
          '&:hover': { bgcolor: cores.amarelo },
        }}
      >
        <PersonOutlined sx={{ color: cores.azul /* COR do ícone */, fontSize: 36 /* TAMANHO do ícone */ }} />
      </IconButton>
      <Menu anchorEl={ancora} open={Boolean(ancora)} onClose={() => setAncora(null)}>
        <Box sx={{ px: 2, py: 1 }}>
          <Typography sx={{ fontWeight: 700, fontSize: 14 /* TAMANHO DA FONTE do nome */ }}>
            {user.nome}
          </Typography>
          <Typography sx={{ color: cores.cinzaTexto, fontSize: 12, textTransform: 'capitalize' }}>
            {user.perfil}
          </Typography>
        </Box>
        <Divider />
        <MenuItem onClick={logout}>Sair</MenuItem>
      </Menu>
    </>
  )
}