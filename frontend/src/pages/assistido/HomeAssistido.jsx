import { Link as RouterLink } from 'react-router-dom'
import { Box, Button, CircularProgress, Divider, Typography } from '@mui/material'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import { useQuery } from '@tanstack/react-query'
import { useAuth } from '../../auth/useAuth'
import { listarCasos } from '../../api/casos'
import { cores } from '../../theme'
import TituloSecao from '../../components/TituloSecao'
import CartaoCaso from '../../components/CartaoCaso'
import { AjudaNPJ } from '../../components/AuthPartes'
import AbaEventos from '../aluno/AbaEventos'

export default function HomeAssistido() {
  const { user } = useAuth()
  const { data, isPending } = useQuery({
    queryKey: ['casos', { situacao: 'em_andamento', por_pagina: 1 }],
    queryFn: () => listarCasos({ situacao: 'em_andamento', por_pagina: 1 }),
  })
  const caso = data?.itens?.[0]
  const total = data?.contagens?.todos ?? 0

  return (
    <>
      <Box
        sx={{
          display: 'flex', alignItems: 'center', gap: 1.5, p: 1.5, mb: 3,
          bgcolor: cores.branco, border: `1px solid ${cores.cinzaBorda}`, borderRadius: '12px',
        }}
      >
        <Box sx={{ width: 48, height: 48, borderRadius: '50%', bgcolor: cores.amarelo, display: 'grid', placeItems: 'center' }}>
          <PersonOutlined sx={{ color: cores.azul }} />
        </Box>
        <Box>
          <Typography sx={{ fontSize: 16 /* TAMANHO DA FONTE do "Olá, nome" */, fontWeight: 700 }}>
            Olá, {user.nome}
          </Typography>
          <Typography sx={{ fontSize: 11, color: cores.cinzaTexto }}>
            {user.cpf_mascarado ? `CPF: ${user.cpf_mascarado} • ` : ''}Bem-vindo(a) de volta!
          </Typography>
        </Box>
      </Box>

      <TituloSecao>Caso em andamento</TituloSecao>
      {isPending && <CircularProgress size={24} />}
      {!isPending && !caso && (
        <Typography sx={{ color: cores.cinzaTexto, fontSize: 13, mb: 2 }}>
          Você não tem caso em andamento.
        </Typography>
      )}
      {caso && <CartaoCaso caso={caso} mostrarAutor />}

      <Button
        component={RouterLink}
        to="/assistido/casos"
        fullWidth
        variant="contained"
        sx={{ minHeight: 56, borderRadius: '12px', fontSize: 18, my: 3 }}
      >
        Meus casos ({total})
      </Button>

      <AbaEventos titulo="Próximos eventos" corTitulo={cores.vermelho} fixa="proximos" limite={3} />

      <Divider sx={{ mt: 3 }} />
      <AjudaNPJ />
    </>
  )
}