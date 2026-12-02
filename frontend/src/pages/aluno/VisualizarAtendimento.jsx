import { useParams } from 'react-router-dom'
import { Alert, Box, CircularProgress, Typography } from '@mui/material'
import CalendarMonthOutlined from '@mui/icons-material/CalendarMonthOutlined'
import AccessTimeOutlined from '@mui/icons-material/AccessTimeOutlined'
import PlaceOutlined from '@mui/icons-material/PlaceOutlined'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import FolderOpenOutlined from '@mui/icons-material/FolderOpenOutlined'
import { useQuery } from '@tanstack/react-query'
import { obterAtendimento } from '../../api/casos'
import { cores } from '../../theme'
import { dataBr } from '../../utils/formatar'
import { mensagemDeErro } from '../../utils/erros'
import { ROTULO_MODALIDADE } from '../../utils/situacao'
import VoltarLink from '../../components/VoltarLink'
import CartaoInfo from '../../components/CartaoInfo'
import { usePortal } from '../../auth/usePortal'

export default function VisualizarAtendimento() {
  const { base, eAssistido } = usePortal()
  const { casoId, atendimentoId } = useParams()
  const { data: a, isPending, error } = useQuery({
    queryKey: ['atendimento', casoId, atendimentoId],
    queryFn: () => obterAtendimento(casoId, atendimentoId),
  })

  return (
    <>
      <VoltarLink para={`${base}/casos/${casoId}/atendimentos`}>Voltar</VoltarLink>
      {isPending && <CircularProgress size={24} />}
      {error && <Alert severity="error">{mensagemDeErro(error, 'Atendimento não encontrado.')}</Alert>}
      {a && (
        <Box>
          <Typography
            component="h2"
            sx={{ color: '#000', fontSize: 20 /* TAMANHO DA FONTE do título do atendimento */, fontWeight: 700, mb: 2 }}
          >
            {a.assunto}
          </Typography>
          <Box sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 1.5, mb: 1.5 }}>
            <CartaoInfo icone={CalendarMonthOutlined} rotulo="Data">{dataBr(a.data)}</CartaoInfo>
            <CartaoInfo icone={AccessTimeOutlined} rotulo="Horário">
              {`Início: ${a.hora_inicio}\nTérmino: ${a.hora_termino ?? '—'}`}
            </CartaoInfo>
            <CartaoInfo icone={PlaceOutlined} rotulo="Modalidade">{ROTULO_MODALIDADE[a.modalidade] ?? '—'}</CartaoInfo>
            <CartaoInfo icone={PersonOutlined} rotulo="Registrado por">{a.registrado_por ?? '—'}</CartaoInfo>
          </Box>
          <CartaoInfo rotulo="Descrição do atendimento" destaque sx={{ mb: 1.5 }}>{a.descricao}</CartaoInfo>
          <CartaoInfo icone={PersonOutlined} rotulo="Participantes do atendimento" destaque sx={{ mb: 1.5 }}>
            {a.participantes ?? '—'}
          </CartaoInfo>
          <CartaoInfo icone={PlaceOutlined} rotulo="Local do atendimento" destaque sx={{ mb: 1.5 }}>
            {a.local ?? '—'}
          </CartaoInfo>
          <CartaoInfo icone={FolderOpenOutlined} rotulo="Caso">
            {a.caso.titulo} - {a.caso.assistido?.nome}
          </CartaoInfo>
          {!eAssistido && (
            <Typography sx={{ color: cores.cinzaTexto, fontSize: 11, mt: 2 }}>
              Editar e excluir atendimento entram em uma etapa futura.
            </Typography>
          )}
        </Box>
      )}
    </>
  )
}