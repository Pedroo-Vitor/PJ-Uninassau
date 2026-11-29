import { useId } from 'react'
import { Box, TextField, Typography } from '@mui/material'
import { cores } from '../theme'

// Rótulo grande acima do campo, como no Figma. O resto das props vai para o TextField.
export default function CampoTexto({ rotulo, id, ...props }) {
  const idGerado = useId()
  const idCampo = id ?? idGerado

  return (
    <Box sx={{ mb: 2.5 }}>
      <Typography
        component="label"
        htmlFor={idCampo}
        sx={{
          display: 'block',
          color: cores.azul, // COR do rótulo do campo
          fontSize: 20, // TAMANHO DA FONTE do rótulo do campo
          fontWeight: 700,
          mb: 1,
        }}
      >
        {rotulo}
      </Typography>
      <TextField id={idCampo} {...props} />
    </Box>
  )
}