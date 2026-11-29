import { Box, Typography } from '@mui/material'
import { cores } from '../theme'

export default function Rodape() {
  return (
    <Box component="footer" sx={{ bgcolor: cores.azul /* COR de fundo do rodapé */, px: 2.5, py: 2 }}>
      <Typography
        sx={{
          color: cores.branco, // COR do texto principal do rodapé
          fontSize: 10, // TAMANHO DA FONTE do texto principal do rodapé
          fontWeight: 700,
        }}
      >
        Núcleo da Prática Jurídica (NPJ) • UNINASSAU
      </Typography>
      <Typography
        sx={{
          color: cores.branco, // COR do texto de direitos autorais
          fontSize: 8, // TAMANHO DA FONTE do texto de direitos autorais
          opacity: 0.85,
          mt: 0.5,
        }}
      >
        © 2026 UNINASSAU. Todos os direitos reservados.
      </Typography>
    </Box>
  )
}