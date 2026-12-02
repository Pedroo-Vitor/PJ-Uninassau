import { Box, Divider, Link, Typography } from '@mui/material'
import { Link as RouterLink } from 'react-router-dom'
import ArrowBackIcon from '@mui/icons-material/ArrowBack'
import { cores } from '../theme'
import { TELEFONE_NPJ } from '../config/npj'

// RF-07: por enquanto o canal é o telefone do NPJ (config/npj.js).
const LINK_CONTATO = `tel:+55${TELEFONE_NPJ.replace(/\D/g, '')}`

export function VoltarParaLogin() {
  return (
    <>
      <Link
        component={RouterLink}
        to="/login"
        underline="none"
        sx={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: 0.5,
          color: cores.vermelho, // COR do link "Voltar para o login"
          fontSize: 14, // TAMANHO DA FONTE do link "Voltar para o login"
        }}
      >
        <ArrowBackIcon sx={{ fontSize: 16 }} />
        Voltar para o login
      </Link>
      <Divider sx={{ mt: 2.5, mb: 3 }} />
    </>
  )
}

export function TituloTela({ titulo, subtitulo }) {
  return (
    <Box sx={{ mb: 2.5 }}>
      <Typography
        component="h1"
        sx={{
          color: cores.azul, // COR do título da tela
          fontSize: 20, // TAMANHO DA FONTE do título da tela
          fontWeight: 700,
        }}
      >
        {titulo}
      </Typography>
      <Typography
        sx={{
          color: cores.cinzaTexto, // COR do subtítulo da tela
          fontSize: 12, // TAMANHO DA FONTE do subtítulo da tela
          mt: 0.5,
        }}
      >
        {subtitulo}
      </Typography>
    </Box>
  )
}

// Caixinha cinza com avisos em lista, logo abaixo de um campo.
export function CaixaInfo({ itens }) {
  return (
    <Box
      sx={{
        bgcolor: cores.fundoInfo, // COR de fundo da caixinha de aviso
        borderRadius: '6px',
        px: 1.25,
        py: 1,
        mt: -1.5,
        mb: 2.5,
      }}
    >
      <Box
        component="ul"
        sx={{
          m: 0,
          pl: 1.75,
          color: cores.cinzaTexto, // COR do texto da caixinha de aviso
          fontSize: 10, // TAMANHO DA FONTE do texto da caixinha de aviso
        }}
      >
        {itens.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </Box>
    </Box>
  )
}

export function AjudaNPJ() {
  return (
    <Box sx={{ textAlign: 'center', mt: 3 }}>
      <Typography
        sx={{
          color: cores.cinzaTexto, // COR do texto "Precisa de ajuda?"
          fontSize: 14, // TAMANHO DA FONTE do texto "Precisa de ajuda?"
        }}
      >
        Precisa de ajuda?
      </Typography>
      <Link
        href={LINK_CONTATO}
        underline="always"
        sx={{
          color: cores.azul, // COR do link "Fale com o NPJ UNINASSAU!"
          fontSize: 14, // TAMANHO DA FONTE do link "Fale com o NPJ UNINASSAU!"
          fontWeight: 700,
        }}
      >
        Fale com o NPJ UNINASSAU!
      </Link>
    </Box>
  )
}