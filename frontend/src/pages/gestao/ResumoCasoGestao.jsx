import { Link as RouterLink } from 'react-router-dom'
import { Box, Button, Typography } from '@mui/material'
import PeopleOutlined from '@mui/icons-material/PeopleOutlined'
import AccessTimeOutlined from '@mui/icons-material/AccessTimeOutlined'
import { useQuery } from '@tanstack/react-query'
import { listarAtendimentos } from '../../api/casos'
import { listarAtividades } from '../../api/acompanhamento'
import { cores } from '../../theme'
import TituloSecao from '../../components/TituloSecao'
import CartaoNumero from '../../components/CartaoNumero'

const estiloBotao = { minHeight: 48, borderRadius: '10px', fontSize: 16 /* TAMANHO DA FONTE dos botões */, mb: 1.5 }

// Fim da Visão Geral da gestão: números do caso e os botões de vínculos e situação.
export default function ResumoCasoGestao({ caso }) {
  const casoId = String(caso.id)
  const atendimentos = useQuery({
    queryKey: ['atendimentos', casoId, 'resumo'],
    queryFn: () => listarAtendimentos(casoId, { por_pagina: 1 }),
  })
  const atividades = useQuery({
    queryKey: ['atividades', { casoId, resumo: true }],
    queryFn: () => listarAtividades(casoId, { por_pagina: 1 }),
  })
  const c = atividades.data?.contagens
  const pendentes = c ? c.no_prazo + c.fora_do_prazo : undefined
  const encerrado = caso.situacao === 'encerrado'

  return (
    <>
      <TituloSecao>Resumo da atividade</TituloSecao>
      <Box sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 1.5, mb: 3 }}>
        <CartaoNumero icone={PeopleOutlined} rotulo="Atendimentos" valor={atendimentos.data?.total} />
        <CartaoNumero icone={AccessTimeOutlined} rotulo="Atividades pendentes" valor={pendentes} />
      </Box>

      {encerrado ? (
        <Typography sx={{ fontSize: 12, color: cores.cinzaTexto, bgcolor: cores.fundoInfo, borderRadius: '6px', p: 1, mb: 1.5 }}>
          Caso encerrado: os vínculos ficam bloqueados. Reabra o caso para alterá-los.
        </Typography>
      ) : (
        <Button component={RouterLink} to={`/gestao/casos/${casoId}/vinculos`} fullWidth variant="contained" sx={estiloBotao}>
          Gerenciar vínculos do caso
        </Button>
      )}
      <Button component={RouterLink} to={`/gestao/casos/${casoId}/situacao`} fullWidth variant="contained" sx={estiloBotao}>
        Alterar a situação do caso
      </Button>
    </>
  )
}