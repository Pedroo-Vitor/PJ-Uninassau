import { Typography } from '@mui/material'
import { cores } from '../theme'

export default function TituloSecao({ children, cor = cores.azul, sx }) {
  return (
    <Typography
      component="h2"
      sx={{
        color: cor, // COR dos títulos de seção ("Meus casos", "Atividades"...)
        fontSize: 24, // TAMANHO DA FONTE dos títulos de seção
        fontWeight: 700,
        mb: 1.5,
        ...sx,
      }}
    >
      {children}
    </Typography>
  )
}