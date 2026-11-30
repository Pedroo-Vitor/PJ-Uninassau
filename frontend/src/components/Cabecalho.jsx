import { Box, Typography } from '@mui/material'
import { cores } from '../theme'
import BotaoPerfil from './BotaoPerfil'

// Se existir src/assets/logo-npj.png (ou .svg/.webp), ele aparece no quadrado
// amarelo. Sem o arquivo, aparece o texto "NPJ" no lugar.
const logos = import.meta.glob('../assets/logo-npj.{png,svg,webp}', {
  eager: true,
  query: '?url',
  import: 'default',
})
const logoUrl = Object.values(logos)[0]

// portal: texto do selo amarelo ("Portal do Aluno"). Quando informado, o cabeçalho
// também mostra o ícone de perfil à direita (telas logadas).
export default function Cabecalho({ portal }) {
  return (
    <Box component="header">
      <Box
        sx={{
          bgcolor: cores.azul, // COR de fundo do cabeçalho
          px: 2.5,
          py: 4.5,
          display: 'flex',
          alignItems: 'center',
          gap: 1.5,
        }}
      >
        {logoUrl ? (
          // Com o arquivo logo-npj.*, mostra só a imagem (ela já traz o quadrado amarelo).
          <Box
            component="img"
            src={logoUrl}
            alt="Logo NPJ UNINASSAU"
            sx={{
              width: 80, // TAMANHO da logo no cabeçalho (largura)
              height: 80, // TAMANHO da logo no cabeçalho (altura)
              flexShrink: 0,
              borderRadius: '8px',
              objectFit: 'contain',
            }}
          />
        ) : (
          // Sem o arquivo: quadrado amarelo com o texto "NPJ" no lugar.
          <Box
            sx={{
              width: 80,
              height: 80,
              flexShrink: 0,
              borderRadius: '8px',
              bgcolor: cores.amarelo, // COR do quadrado reserva
              display: 'grid',
              placeItems: 'center',
            }}
          >
            <Typography sx={{ color: cores.azul, fontSize: 20, fontWeight: 800 }}>
              NPJ
            </Typography>
          </Box>
        )}
        <Box>
          <Typography
            sx={{
              color: cores.amarelo, // COR do título "NPJ UNINASSAU"
              fontSize: 20, // TAMANHO DA FONTE do título "NPJ UNINASSAU"
              fontWeight: 800,
              lineHeight: 1.2,
            }}
          >
            NPJ
            <br />
            UNINASSAU
          </Typography>
          <Typography
            sx={{
              color: cores.branco, // COR do subtítulo do cabeçalho
              fontSize: 14, // TAMANHO DA FONTE do subtítulo do cabeçalho
              fontWeight: 600,
              mt: 1.5,
            }}
          >
            Núcleo de Prática Jurídica
          </Typography>
          {portal && (
            <Typography
              component="span"
              sx={{
                display: 'inline-block',
                mt: 1,
                px: 0.5,
                bgcolor: cores.amarelo, // COR de fundo do selo "Portal do Aluno"
                color: cores.azul, // COR do texto do selo
                fontSize: 11, // TAMANHO DA FONTE do selo
                fontWeight: 700,
              }}
            >
              {portal}
            </Typography>
          )}
        </Box>
        {portal && (
          <Box sx={{ ml: 'auto' }}>
            <BotaoPerfil />
          </Box>
        )}
      </Box>
      {/* Faixa amarela e vermelha */}
      <Box sx={{ height: 3, bgcolor: cores.amarelo }} />
      <Box sx={{ height: 3, bgcolor: cores.vermelho }} />
    </Box>
  )
}