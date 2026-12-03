import { useParams } from 'react-router-dom'
import { Alert, Box, CircularProgress, Typography } from '@mui/material'
import CalendarMonthOutlined from '@mui/icons-material/CalendarMonthOutlined'
import AccessTimeOutlined from '@mui/icons-material/AccessTimeOutlined'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import FolderOpenOutlined from '@mui/icons-material/FolderOpenOutlined'
import { useQuery } from '@tanstack/react-query'
import { obterOrientacao } from '../../api/acompanhamento'
import { cores } from '../../theme'
import { dataBr, horaBr } from '../../utils/formatar'
import { mensagemDeErro } from '../../utils/erros'
import VoltarLink from '../../components/VoltarLink'
import CartaoInfo from '../../components/CartaoInfo'
import { usePortal } from '../../auth/usePortal'

export default function VisualizarOrientacao() {
  const { casoId, orientacaoId } = useParams()
  const { data: o, isPending, error } = useQuery({
    queryKey: ['orientacao', casoId, orientacaoId],
    queryFn: () => obterOrientacao(casoId, orientacaoId),
  })
  const { base } = usePortal()

  return (
    <>
      <VoltarLink para={`${base}/casos/${casoId}/orientacoes`}>Voltar</VoltarLink>
      {isPending && <CircularProgress size={24} />}
      {error && <Alert severity="error">{mensagemDeErro(error, 'Orientação não encontrada.')}</Alert>}
      {o && (
        <Box>
          <Typography component="h2" sx={{ color: '#000', fontSize: 20, fontWeight: 700, mb: 2 }}>
            {o.titulo ?? 'Orientação'}
          </Typography>
          <Box sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 1.5, mb: 1.5 }}>
            <CartaoInfo icone={CalendarMonthOutlined} rotulo="Data da atribuição">{dataBr(o.criado_em)}</CartaoInfo>
            <CartaoInfo icone={AccessTimeOutlined} rotulo="Horário">{horaBr(o.criado_em)}</CartaoInfo>
          </Box>
          <CartaoInfo icone={PersonOutlined} rotulo="Professor(a)" sx={{ mb: 1.5 }}>
            {o.professor?.nome ?? '—'}
          </CartaoInfo>
          <CartaoInfo rotulo="Orientação do professor" destaque sx={{ mb: 1.5 }}>{o.texto}</CartaoInfo>
          <CartaoInfo icone={PersonOutlined} rotulo="Destinatário" destaque sx={{ mb: 1.5 }}>
            <Box component="ul" sx={{ m: 0, pl: 2.5, color: cores.azul }}>
              {o.destinatarios.map((d) => (
                <li key={d.id}>{d.nome}</li>
              ))}
            </Box>
          </CartaoInfo>
          <CartaoInfo icone={FolderOpenOutlined} rotulo="Caso">
            {o.caso.titulo} - {o.caso.assistido?.nome}
          </CartaoInfo>
        </Box>
      )}
    </>
  )
}