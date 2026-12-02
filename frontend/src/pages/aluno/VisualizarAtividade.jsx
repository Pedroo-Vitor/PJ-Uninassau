import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { Alert, Box, Button, CircularProgress, TextField, Typography } from '@mui/material'
import CalendarMonthOutlined from '@mui/icons-material/CalendarMonthOutlined'
import AccessTimeOutlined from '@mui/icons-material/AccessTimeOutlined'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import FolderOpenOutlined from '@mui/icons-material/FolderOpenOutlined'
import WarningAmberOutlined from '@mui/icons-material/WarningAmberOutlined'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { desfazerEntrega, entregarAtividade, obterAtividade } from '../../api/acompanhamento'
import { cores } from '../../theme'
import { dataBr, horaBr } from '../../utils/formatar'
import { errosDeCampo, mensagemDeErro } from '../../utils/erros'
import { estadoDaAtividade } from '../../utils/situacao'
import { HORA_LIMITE_ENTREGA } from '../../config/npj'
import VoltarLink from '../../components/VoltarLink'
import CartaoInfo from '../../components/CartaoInfo'
import ChipAtividade from '../../components/ChipAtividade'

function Formulario({ a, casoId, chave }) {
  const queryClient = useQueryClient()
  const [resposta, setResposta] = useState(a.resposta ?? '')
  const editavel = a.status === 'pendente' || a.status === 'revisao'

  const aoConcluir = (atualizada) => {
    queryClient.setQueryData(chave, atualizada)
    queryClient.invalidateQueries({ queryKey: ['atividades'] })
    queryClient.invalidateQueries({ queryKey: ['prazos'] })
  }
  const entregar = useMutation({
    mutationFn: () => entregarAtividade(casoId, a.id, { resposta }),
    onSuccess: aoConcluir,
  })
  const desfazer = useMutation({
    mutationFn: () => desfazerEntrega(casoId, a.id),
    onSuccess: aoConcluir,
  })
  const erros = errosDeCampo(entregar.error)
  const erroGeral = (entregar.isError && Object.keys(erros).length === 0 && entregar.error) || desfazer.error

  return (
    <>
      <Typography sx={{ fontSize: 16, fontWeight: 700, color: '#000', mb: 0.75 }}>
        Descrição do trabalho realizado
      </Typography>
      <TextField
        value={resposta}
        onChange={(e) => setResposta(e.target.value)}
        disabled={!editavel}
        error={!!erros.resposta}
        multiline
        minRows={4}
        placeholder="Descreva brevemente o trabalho desenvolvido"
      />
      {erros.resposta && (
        <Typography sx={{ color: cores.vermelho, fontSize: 12, mt: 0.5 }}>{erros.resposta}</Typography>
      )}
      <Typography sx={{ color: cores.cinzaTexto, fontSize: 11, mt: 1, mb: 2.5 }}>
        O envio de arquivos junto com a entrega entra com a aba Documentos, em uma etapa futura.
      </Typography>

      <CartaoInfo icone={PersonOutlined} rotulo="Destinatário" destaque sx={{ mb: 1.5 }}>
        {a.professor?.nome ?? '—'}
      </CartaoInfo>
      <CartaoInfo icone={FolderOpenOutlined} rotulo="Caso" sx={{ mb: 3 }}>
        {a.caso.titulo} - {a.caso.assistido?.nome}
      </CartaoInfo>

      {erroGeral && <Alert severity="error" sx={{ mb: 2 }}>{mensagemDeErro(erroGeral)}</Alert>}

      {editavel && (
        <Button
          fullWidth
          variant="contained"
          disabled={entregar.isPending}
          onClick={() => entregar.mutate()}
          sx={{ minHeight: 52, fontSize: 18, bgcolor: cores.verde /* COR do botão ENTREGAR */, '&:hover': { bgcolor: cores.verde } }}
        >
          {entregar.isPending ? 'Entregando...' : 'Entregar'}
        </Button>
      )}
      {a.status === 'entregue' && (
        <>
          {a.pode_desfazer_entrega && (
            <Button
              fullWidth
              variant="contained"
              disabled={desfazer.isPending}
              onClick={() => desfazer.mutate()}
              sx={{ minHeight: 52, fontSize: 18, bgcolor: cores.laranja /* COR do botão DESFAZER */, color: cores.branco, '&:hover': { bgcolor: cores.laranja } }}
            >
              {desfazer.isPending ? 'Desfazendo...' : 'Desfazer entrega'}
            </Button>
          )}
          <Typography
            sx={{ fontSize: 10, color: cores.cinzaTexto, bgcolor: cores.fundoInfo, borderRadius: '6px', p: 1, mt: 1.5 }}
          >
            Só é possível desfazer a entrega em até 24 horas após o envio. Após esse prazo, não será mais
            possível desfazê-la.
          </Typography>
        </>
      )}
    </>
  )
}

export default function VisualizarAtividade() {
  const { casoId, atividadeId } = useParams()
  const chave = ['atividade', casoId, atividadeId]
  const { data: a, isPending, error } = useQuery({
    queryKey: chave,
    queryFn: () => obterAtividade(casoId, atividadeId),
  })

  return (
    <>
      <VoltarLink para={`/aluno/casos/${casoId}/atividades`}>Voltar</VoltarLink>
      {isPending && <CircularProgress size={24} />}
      {error && <Alert severity="error">{mensagemDeErro(error, 'Atividade não encontrada.')}</Alert>}
      {a && (
        <Box>
          <ChipAtividade chave={estadoDaAtividade(a)} bloco />
          <Typography component="h2" sx={{ color: '#000', fontSize: 20, fontWeight: 700, my: 2 }}>
            {a.titulo}
          </Typography>

          {a.status === 'revisao' && (
            <Alert severity="warning" sx={{ mb: 2 }}>
              O professor devolveu esta atividade para revisão. Leia a orientação na aba Orientações,
              ajuste o trabalho e entregue novamente.
            </Alert>
          )}

          <Box sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 1.5, mb: 1.5 }}>
            <CartaoInfo icone={CalendarMonthOutlined} rotulo="Data da atribuição">
              {dataBr(a.criada_em) || '—'}
            </CartaoInfo>
            <CartaoInfo icone={AccessTimeOutlined} rotulo="Prazo de entrega">
              {`${dataBr(a.prazo)}\nAté às ${HORA_LIMITE_ENTREGA}`}
            </CartaoInfo>
          </Box>
          <CartaoInfo icone={PersonOutlined} rotulo="Professor(a)" sx={{ mb: 1.5 }}>
            {a.professor?.nome ?? '—'}
          </CartaoInfo>
          <CartaoInfo rotulo="Atividade" destaque sx={{ mb: 1.5 }}>{a.descricao}</CartaoInfo>

          {a.observacao && (
            <Box sx={{ border: `1px solid ${cores.vermelho}`, borderRadius: '12px', bgcolor: cores.branco, p: 1.5, mb: 2 }}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.75, mb: 0.75 }}>
                <WarningAmberOutlined sx={{ fontSize: 20, color: cores.vermelho }} />
                <Typography sx={{ color: cores.vermelho, fontSize: 16, fontWeight: 700 }}>Observação!</Typography>
              </Box>
              <Typography sx={{ color: cores.vermelho, fontSize: 13, fontStyle: 'italic' }}>{a.observacao}</Typography>
            </Box>
          )}

          {a.entregue_em && (
            <Box sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 1.5, mb: 2 }}>
              <CartaoInfo icone={CalendarMonthOutlined} rotulo="Data da entrega">{dataBr(a.entregue_em)}</CartaoInfo>
              <CartaoInfo icone={AccessTimeOutlined} rotulo="Horário">{`Às ${horaBr(a.entregue_em)}`}</CartaoInfo>
            </Box>
          )}
          {a.status === 'validada' && (
            <Alert severity="success" sx={{ mb: 2 }}>Atividade validada pelo professor.</Alert>
          )}

          {/* key: ao mudar o status (entregar/desfazer), o formulário recomeça com a resposta salva */}
          <Formulario key={a.status} a={a} casoId={casoId} chave={chave} />
        </Box>
      )}
    </>
  )
}