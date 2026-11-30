import { Link as RouterLink } from 'react-router-dom'
import { Box, Button, CircularProgress, Typography } from '@mui/material'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import { useQuery } from '@tanstack/react-query'
import { useAuth } from '../../auth/useAuth'
import { listarCasos } from '../../api/casos'
import { cores } from '../../theme'
import { mascararMatricula } from '../../utils/formatar'
import TituloSecao from '../../components/TituloSecao'
import CartaoCaso from '../../components/CartaoCaso'
import AvisoEmConstrucao from '../../components/AvisoEmConstrucao'

const ATALHOS = [
  { rotulo: 'Casos', para: '/aluno/casos' },
  { rotulo: 'Atividades', para: '/aluno/atividades' },
  { rotulo: 'Orientações', para: '/aluno/orientacoes' },
  { rotulo: 'Eventos', para: '/aluno/eventos' },
]

export default function HomeAluno() {
  const { user } = useAuth()
  const { data, isPending } = useQuery({
    queryKey: ['casos', { situacao: 'em_andamento', por_pagina: 1 }],
    queryFn: () => listarCasos({ situacao: 'em_andamento', por_pagina: 1 }),
  })
  const caso = data?.itens?.[0]

  return (
    <>
      {/* Boas-vindas */}
      <Box
        sx={{
          display: 'flex',
          alignItems: 'center',
          gap: 1.5,
          p: 1.5,
          mb: 3,
          bgcolor: cores.branco,
          border: `1px solid ${cores.cinzaBorda}`,
          borderRadius: '12px',
        }}
      >
        <Box sx={{ width: 48, height: 48, borderRadius: '50%', bgcolor: cores.amarelo, display: 'grid', placeItems: 'center' }}>
          <PersonOutlined sx={{ color: cores.azul }} />
        </Box>
        <Box>
          <Typography sx={{ fontSize: 16 /* TAMANHO DA FONTE do "Olá, nome" */, fontWeight: 700 }}>
            Olá, {user.nome}
          </Typography>
          <Typography sx={{ fontSize: 11 /* TAMANHO DA FONTE da matrícula */, color: cores.cinzaTexto }}>
            Matrícula: {mascararMatricula(user.matricula)} • Bem-vindo(a) de volta!
          </Typography>
        </Box>
      </Box>

      {/* Atalhos */}
      <Box sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 2.5, px: 2, mb: 4 }}>
        {ATALHOS.map((atalho) => (
          <Button
            key={atalho.rotulo}
            component={RouterLink}
            to={atalho.para}
            variant="contained"
            sx={{ minHeight: 64, borderRadius: '12px', fontSize: 16 /* TAMANHO DA FONTE dos atalhos */, textTransform: 'none' }}
          >
            {atalho.rotulo}
          </Button>
        ))}
      </Box>

      <TituloSecao>Caso em andamento</TituloSecao>
      {isPending && <CircularProgress size={24} />}
      {!isPending && !caso && (
        <Typography sx={{ color: cores.cinzaTexto, fontSize: 13, mb: 2 }}>
          Você não tem caso em andamento.
        </Typography>
      )}
      {caso && <CartaoCaso caso={caso} mostrarAutor />}

      {/* As demais seções dependem das etapas de Atividades, Orientações e Eventos (Dia 3). */}
      <TituloSecao sx={{ mt: 3 }}>Próximas atividades</TituloSecao>
      <AvisoEmConstrucao titulo="Atividades" />
      <TituloSecao sx={{ mt: 3 }}>Orientações do professor(a)</TituloSecao>
      <AvisoEmConstrucao titulo="Orientações" />
      <TituloSecao sx={{ mt: 3 }} cor={cores.vermelho}>Próximos eventos</TituloSecao>
      <AvisoEmConstrucao titulo="Eventos" />
    </>
  )
}