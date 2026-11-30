import { Outlet } from 'react-router-dom'
import { Box } from '@mui/material'
import Cabecalho from './Cabecalho'
import Rodape from './Rodape'
import { useAuth } from '../auth/useAuth'
import { NOME_PORTAL } from '../auth/perfis'

// Moldura das telas logadas: cabeçalho com selo do portal + conteúdo + rodapé.
export default function LayoutPortal() {
  const { user } = useAuth()
  return (
    <>
      <Cabecalho portal={NOME_PORTAL[user.perfil]} />
      <Box component="main" sx={{ flex: 1, px: 2.5, pt: 2.5, pb: 4 }}>
        <Outlet />
      </Box>
      <Rodape />
    </>
  )
}