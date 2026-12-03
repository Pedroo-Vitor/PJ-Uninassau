import { Link as RouterLink } from 'react-router-dom'
import { Box, Button, CircularProgress, Link, Typography } from '@mui/material'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import CalendarMonthOutlined from '@mui/icons-material/CalendarMonthOutlined'
import AccessTimeOutlined from '@mui/icons-material/AccessTimeOutlined'
import { useQuery } from '@tanstack/react-query'
import { useAuth } from '../../auth/useAuth'
import { listarCasos, obterPainel } from '../../api/casos'
import { cores } from '../../theme'
import { mascararMatricula } from '../../utils/formatar'
import { TELEFONE_NPJ } from '../../config/npj'
import TituloSecao from '../../components/TituloSecao'
import CartaoCaso from '../../components/CartaoCaso'
import AbaAtividades from '../aluno/AbaAtividades'
import AbaEventos from '../aluno/AbaEventos'

const ATALHOS = [
  { rotulo: 'Casos', para: '/professor/casos' },
  { rotulo: 'Atividades', para: '/professor/atividades' },
  { rotulo: 'Eventos', para: '/professor/eventos' },
  { rotulo: 'Alunos', para: '/professor/alunos' },
]
const LIMITE_CASOS = 3 // quantos casos em andamento aparecem na tela inicial

function Numero({ icone: Icone, rotulo, valor, sx }) {
  return (
    <Box sx={{ border: `1px solid ${cores.cinzaBorda}`, borderRadius: '12px', bgcolor: cores.branco, p: 1.5, ...sx }}>
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.75 }}>
        <Icone sx={{ fontSize: 18, color: cores.azul }} />
        <Typography sx={{ fontSize: 13, color: cores.azul }}>{rotulo}</Typography>
      </Box>
      <Typography sx={{ fontSize: 22 /* TAMANHO DA FONTE dos números */, fontWeight: 700, color: '#000', textAlign: 'center' }}>
        {valor ?? '—'}
      </Typography>
    </Box>
  )
}

export default function HomeProfessor() {
  const { user } = useAuth()
  const painel = useQuery({ queryKey: ['painel'], queryFn: obterPainel })
  const casos = useQuery({
    queryKey: ['casos', { situacao: 'em_andamento', por_pagina: LIMITE_CASOS }],
    queryFn: () => listarCasos({ situacao: 'em_andamento', por_pagina: LIMITE_CASOS }),
  })
  const p = painel.data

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
          <Typography sx={{ fontSize: 16, fontWeight: 700 }}>Olá, {user.nome}</Typography>
          <Typography sx={{ fontSize: 11, color: cores.cinzaTexto }}>
            Matrícula: {mascararMatricula(user.matricula)} • Bem-vindo(a) de volta
          </Typography>
        </Box>
      </Box>

      {/* Números */}
      <Box sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 2, mb: 3 }}>
        <Numero icone={CalendarMonthOutlined} rotulo="Casos supervisionados" valor={p?.casos.todos} />
        <Numero icone={AccessTimeOutlined} rotulo="Atividades para corrigir" valor={p?.atividades_para_corrigir} />
        <Numero icone={PersonOutlined} rotulo="Alunos vinculados" valor={p?.alunos_vinculados} sx={{ gridColumn: '1 / -1' }} />
      </Box>

      {/* Atalhos */}
      <Box sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 2.5, px: 3, mb: 4 }}>
        {ATALHOS.map((atalho) => (
          <Button
            key={atalho.rotulo}
            component={RouterLink}
            to={atalho.para}
            variant="contained"
            sx={{ minHeight: 56, borderRadius: '12px', fontSize: 16, textTransform: 'none' }}
          >
            {atalho.rotulo}
          </Button>
        ))}
      </Box>

      <TituloSecao>Casos em andamento</TituloSecao>
      {casos.isPending && <CircularProgress size={24} />}
      {casos.data?.itens.length === 0 && (
        <Typography sx={{ color: cores.cinzaTexto, fontSize: 13, mb: 2 }}>Nenhum caso em andamento.</Typography>
      )}
      {casos.data?.itens.map((caso) => <CartaoCaso key={caso.id} caso={caso} mostrarAutor />)}

      <Box sx={{ mt: 3 }}>
        <AbaAtividades titulo="Atividades para corrigir" fixa="para_corrigir" limite={3} />
      </Box>
      <Box sx={{ mt: 3 }}>
        <AbaEventos titulo="Próximos eventos" corTitulo={cores.vermelho} fixa="proximos" limite={3} />
      </Box>

      <Box sx={{ borderTop: `1px solid ${cores.cinzaBorda}`, mt: 3, pt: 3, textAlign: 'center' }}>
        <Typography sx={{ color: cores.cinzaTexto, fontSize: 14 }}>Precisa de ajuda?</Typography>
        <Link
          href={`tel:${TELEFONE_NPJ.replace(/\D/g, '')}`}
          sx={{ color: cores.azul, fontWeight: 700, fontSize: 15 }}
        >
          Fale com o NPJ UNINASSAU!
        </Link>
      </Box>
    </>
  )
}