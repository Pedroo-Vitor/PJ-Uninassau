import { Box } from '@mui/material'
import Cabecalho from './Cabecalho'
import Rodape from './Rodape'

// Moldura das telas de Login, Esqueceu a senha e Primeiro acesso.
export default function LayoutAuth({ children }) {
  return (
    <>
      <Cabecalho />
      <Box component="main" sx={{ flex: 1, px: 2.5, pt: 3, pb: 4 }}>
        {children}
      </Box>
      <Rodape />
    </>
  )
}