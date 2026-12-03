import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { Alert, Box, Button, CircularProgress, TextField, Typography } from '@mui/material'
import CalendarMonthOutlined from '@mui/icons-material/CalendarMonthOutlined'
import AccessTimeOutlined from '@mui/icons-material/AccessTimeOutlined'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import FolderOpenOutlined from '@mui/icons-material/FolderOpenOutlined'
import WarningAmberOutlined from '@mui/icons-material/WarningAmberOutlined'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { obterAtividade, validarAtividade } from '../../api/acompanhamento'
import { cores } from '../../theme'
import { dataBr, hojeLocal, horaBr } from '../../utils/formatar'
import { errosDeCampo, mensagemDeErro } from '../../utils/erros'
import { estadoDaAtividade } from '../../utils/situacao'
import { HORA_LIMITE_ENTREGA } from '../../config/npj'
import VoltarLink from '../../components/VoltarLink'
import CartaoInfo from '../../components/CartaoInfo'
import CampoForm from '../../components/CampoForm'
import ChipAtividade from '../../components/ChipAtividade'

// Validar ou devolver para revisão. Só aparece com a atividade entregue.
function Avaliacao({ a, casoId, chave }) {
  const queryClient = useQueryClient()
  const [devolvendo, setDevolvendo] = useState(false)
  const [comentario, setComentario] = useState('')
  const [novoPrazo, setNovoPrazo] = useState('')

  const avaliar = useMutation({
    mutationFn: (resultado) =>
      validarAtividade(casoId, a.id, {
        resultado,
        comentario: resultado === 'revisao' ? comentario : null,
        novo_prazo: resultado === 'revisao' && novoPrazo ? novoPrazo : null,
      }),
    onSuccess: (atualizada) => {
      queryClient.setQueryData(chave, atualizada)
      queryClient.invalidateQueries({ queryKey: ['atividades'] })
      queryClient.invalidateQueries({ queryKey: ['orientacoes'] })
      queryClient.invalidateQueries({ queryKey: ['prazos'] })
      queryClient.invalidateQueries({ queryKey: ['painel'] })
    },
  })
  const erros = errosDeCampo(avaliar.error)
  const semDetalhes = avaliar.isError && Object.keys(erros).length === 0

  if (!devolvendo) {
    return (
      <>
        {semDetalhes && <Alert severity="error" sx={{ mb: 2 }}>{mensagemDeErro(avaliar.error)}</Alert>}
        <Box sx={{ display: 'flex', gap: 2 }}>
          <Button
            fullWidth
            variant="contained"
            color="secondary"
            onClick={() => setDevolvendo(true)}
            sx={{ minHeight: 52, fontSize: 15 }}
          >
            Devolver para revisão
          </Button>
          <Button
            fullWidth
            variant="contained"
            disabled={avaliar.isPending}
            onClick={() => avaliar.mutate('validada')}
            sx={{ minHeight: 52, fontSize: 15, bgcolor: cores.verde /* COR do botão VALIDAR */, '&:hover': { bgcolor: cores.verde } }}
          >
            {avaliar.isPending ? 'Validando...' : 'Validar'}
          </Button>
        </Box>
      </>
    )
  }

  return (
    <Box
      component="form"
      noValidate
      onSubmit={(e) => {
        e.preventDefault()
        avaliar.mutate('revisao')
      }}
    >
      <CampoForm rotulo="O que precisa ser revisado" alerta erro={erros.comentario}>
        <TextField
          value={comentario}
          onChange={(e) => setComentario(e.target.value)}
          error={!!erros.comentario}
          multiline
          minRows={4}
          placeholder="Explique ao aluno o que ajustar. Este texto vira uma orientação para ele."
        />
      </CampoForm>
      <CampoForm
        rotulo="Novo prazo (opcional)"
        icone={CalendarMonthOutlined}
        erro={erros.novo_prazo}
        ajuda="Deixe em branco para manter o prazo atual."
      >
        <TextField
          value={novoPrazo}
          onChange={(e) => setNovoPrazo(e.target.value)}
          error={!!erros.novo_prazo}
          type="date"
          slotProps={{ htmlInput: { min: hojeLocal() } }}
        />
      </CampoForm>
      {semDetalhes && <Alert severity="error" sx={{ mb: 2 }}>{mensagemDeErro(avaliar.error)}</Alert>}
      <Box sx={{ display: 'flex', gap: 2 }}>
        <Button fullWidth variant="outlined" onClick={() => setDevolvendo(false)} sx={{ minHeight: 52, fontSize: 15 }}>
          Voltar
        </Button>
        <Button
          fullWidth
          type="submit"
          variant="contained"
          color="secondary"
          disabled={avaliar.isPending}
          sx={{ minHeight: 52, fontSize: 15 }}
        >
          {avaliar.isPending ? 'Enviando...' : 'Devolver'}
        </Button>
      </Box>
    </Box>
  )
}

export default function AvaliarAtividade() {
  const { casoId, atividadeId } = useParams()
  const chave = ['atividade', casoId, atividadeId]
  const { data: a, isPending, error } = useQuery({
    queryKey: chave,
    queryFn: () => obterAtividade(casoId, atividadeId),
  })

  return (
    <>
      <VoltarLink para={`/professor/casos/${casoId}/atividades`}>Voltar</VoltarLink>
      {isPending && <CircularProgress size={24} />}
      {error && <Alert severity="error">{mensagemDeErro(error, 'Atividade não encontrada.')}</Alert>}
      {a && (
        <Box>
          <ChipAtividade chave={estadoDaAtividade(a)} bloco />
          <Typography component="h2" sx={{ color: '#000', fontSize: 20, fontWeight: 700, my: 2 }}>
            {a.titulo}
          </Typography>

          <Box sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 1.5, mb: 1.5 }}>
            <CartaoInfo icone={CalendarMonthOutlined} rotulo="Data da atribuição">
              {dataBr(a.criada_em) || '—'}
            </CartaoInfo>
            <CartaoInfo icone={AccessTimeOutlined} rotulo="Prazo de entrega">
              {`${dataBr(a.prazo)}\nAté às ${HORA_LIMITE_ENTREGA}`}
            </CartaoInfo>
          </Box>
          <CartaoInfo icone={PersonOutlined} rotulo="Aluno(a)" sx={{ mb: 1.5 }}>
            {a.aluno?.nome ?? '—'}
          </CartaoInfo>
          <CartaoInfo rotulo="Atividade" destaque sx={{ mb: 1.5 }}>{a.descricao}</CartaoInfo>

          {a.observacao && (
            <Box sx={{ border: `1px solid ${cores.vermelho}`, borderRadius: '12px', bgcolor: cores.branco, p: 1.5, mb: 1.5 }}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.75, mb: 0.75 }}>
                <WarningAmberOutlined sx={{ fontSize: 20, color: cores.vermelho }} />
                <Typography sx={{ color: cores.vermelho, fontSize: 16, fontWeight: 700 }}>Observação!</Typography>
              </Box>
              <Typography sx={{ color: cores.vermelho, fontSize: 13, fontStyle: 'italic' }}>{a.observacao}</Typography>
            </Box>
          )}
          <CartaoInfo icone={FolderOpenOutlined} rotulo="Caso" sx={{ mb: 2.5 }}>
            {a.caso.titulo} - {a.caso.assistido?.nome}
          </CartaoInfo>

          <Box sx={{ borderTop: `1px solid ${cores.cinzaBorda}`, pt: 2.5 }} />

          {a.entregue_em && (
            <Box sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 1.5, mb: 1.5 }}>
              <CartaoInfo icone={CalendarMonthOutlined} rotulo="Data da entrega">{dataBr(a.entregue_em)}</CartaoInfo>
              <CartaoInfo icone={AccessTimeOutlined} rotulo="Horário">{`Às ${horaBr(a.entregue_em)}`}</CartaoInfo>
            </Box>
          )}
          {a.resposta && (
            <CartaoInfo rotulo="Descrição do trabalho realizado" destaque sx={{ mb: 2.5 }}>
              {a.resposta}
            </CartaoInfo>
          )}

          {a.status === 'pendente' && <Alert severity="info">Aguardando a entrega do aluno.</Alert>}
          {a.status === 'revisao' && (
            <Alert severity="warning">Devolvida para revisão. Aguardando nova entrega do aluno.</Alert>
          )}
          {a.status === 'validada' && (
            <Alert severity="success">Atividade validada em {dataBr(a.validada_em)}.</Alert>
          )}
          {/* key: depois de avaliar, o formulário recomeça limpo */}
          {a.status === 'entregue' && <Avaliacao key={a.status} a={a} casoId={casoId} chave={chave} />}
        </Box>
      )}
    </>
  )
}