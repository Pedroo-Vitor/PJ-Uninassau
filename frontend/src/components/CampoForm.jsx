import { Box, Typography } from '@mui/material'
import WarningAmberOutlined from '@mui/icons-material/WarningAmberOutlined'
import { cores } from '../theme'

// Rótulo em negrito acima do campo + mensagem de erro, como nos formulários do design.
// alerta: rótulo vermelho com ícone (campo "Observação").
export default function CampoForm({ rotulo, icone: Icone, alerta = false, erro, ajuda, children }) {
  const cor = alerta ? cores.vermelho : '#000'
  return (
    <Box sx={{ mb: 2.5 }}>
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.75, mb: 0.75 }}>
        {alerta && <WarningAmberOutlined sx={{ fontSize: 18, color: cor }} />}
        {!alerta && Icone && <Icone sx={{ fontSize: 18, color: cor }} />}
        <Typography sx={{ fontSize: 16 /* TAMANHO DA FONTE dos rótulos do formulário */, fontWeight: 700, color: cor }}>
          {rotulo}
        </Typography>
      </Box>
      {children}
      {ajuda && !erro && <Typography sx={{ color: cores.cinzaTexto, fontSize: 11, mt: 0.5 }}>{ajuda}</Typography>}
      {erro && <Typography sx={{ color: cores.vermelho, fontSize: 12, mt: 0.5 }}>{erro}</Typography>}
    </Box>
  )
}