import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { Alert, Box, CircularProgress, Radio, TextField, Typography } from '@mui/material'
import FolderOpenOutlined from '@mui/icons-material/FolderOpenOutlined'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { alterarSituacao, obterCaso } from '../../api/casos'
import { cores } from '../../theme'
import { SITUACOES } from '../../utils/situacao'
import { errosDeCampo, mensagemDeErro } from '../../utils/erros'
import VoltarLink from '../../components/VoltarLink'
import CartaoInfo from '../../components/CartaoInfo'
import CampoForm from '../../components/CampoForm'
import BotoesFormulario from '../../components/BotoesFormulario'
import { usePortal } from '../../auth/usePortal'

const LIMITE_JUSTIFICATIVA = 200 // igual ao backend (vai para o histórico)

function OpcaoSituacao({ valor, escolhida, desabilitada, onEscolher }) {
  const ativa = valor === escolhida
  return (
    <Box
      component="label"
      sx={{
        display: 'flex',
        alignItems: 'center',
        gap: 1,
        px: 1,
        mb: 1,
        border: `1px solid ${ativa ? cores.azul : cores.cinzaBorda}`, // COR da borda da opção
        borderRadius: '10px',
        bgcolor: ativa ? cores.azulClaro : cores.branco, // COR de fundo da opção escolhida
        cursor: desabilitada ? 'default' : 'pointer',
        opacity: desabilitada ? 0.6 : 1,
      }}
    >
      <Radio
        checked={ativa}
        disabled={desabilitada}
        onChange={() => onEscolher(valor)}
        value={valor}
        size="small"
        sx={{ color: cores.azul, '&.Mui-checked': { color: cores.azul } }}
      />
      <Typography sx={{ fontSize: 15, fontWeight: 700, color: cores.azul }}>
        {SITUACOES[valor].rotulo}
        {desabilitada ? ' (atual)' : ''}
      </Typography>
    </Box>
  )
}

export default function AlterarSituacao() {
  const { casoId } = useParams()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const { base, eGestao } = usePortal() // tela usada pelo professor e pela gestão
  const voltar = `${base}/casos/${casoId}`
  const { data: caso, isPending, error } = useQuery({ queryKey: ['caso', casoId], queryFn: () => obterCaso(casoId) })

  const [nova, setNova] = useState('')
  const [justificativa, setJustificativa] = useState('')
  const salvar = useMutation({
    mutationFn: () => alterarSituacao(casoId, { situacao: nova, justificativa }),
    onSuccess: (atualizado) => {
      queryClient.setQueryData(['caso', casoId], atualizado)
      queryClient.invalidateQueries({ queryKey: ['casos'] })
      queryClient.invalidateQueries({ queryKey: ['painel'] })
      queryClient.invalidateQueries({ queryKey: ['dashboard'] })
      navigate(voltar)
    },
  })
  const erros = errosDeCampo(salvar.error)
  const semDetalhes = salvar.isError && Object.keys(erros).length === 0

  return (
    <>
      <VoltarLink para={voltar}>Voltar</VoltarLink>
      {isPending && <CircularProgress size={24} />}
      {error && <Alert severity="error">{mensagemDeErro(error, 'Caso não encontrado.')}</Alert>}
      {caso && caso.situacao === 'encerrado' && !eGestao && (
        <Alert severity="info">Caso encerrado. Só a gestão do NPJ pode reabri-lo.</Alert>
      )}
      {caso && (caso.situacao !== 'encerrado' || eGestao) && (
        <Box
          component="form"
          noValidate
          onSubmit={(e) => {
            e.preventDefault()
            salvar.mutate()
          }}
        >
          <CartaoInfo icone={FolderOpenOutlined} rotulo="Caso" sx={{ mb: 1.5 }}>
            {caso.titulo} - {caso.assistido?.nome}
          </CartaoInfo>
          <CartaoInfo icone={FolderOpenOutlined} rotulo="Situação atual do caso" sx={{ mb: 2.5 }}>
            {SITUACOES[caso.situacao]?.rotulo ?? caso.situacao}
          </CartaoInfo>

          <CampoForm rotulo="Nova situação" erro={erros.situacao}>
            {Object.keys(SITUACOES).map((valor) => (
              <OpcaoSituacao
                key={valor}
                valor={valor}
                escolhida={nova}
                desabilitada={valor === caso.situacao}
                onEscolher={setNova}
              />
            ))}
            {nova === 'encerrado' && !eGestao && (
              <Typography sx={{ fontSize: 11, color: cores.vermelho, mt: 0.5 }}>
                O encerramento fica registrado com a data de hoje. Depois de encerrado, só a gestão reabre o caso.
              </Typography>
            )}
          </CampoForm>

          <CampoForm
            rotulo="Justificativa da alteração"
            erro={erros.justificativa}
            ajuda={`${justificativa.length}/${LIMITE_JUSTIFICATIVA} caracteres`}
          >
            <TextField
              value={justificativa}
              onChange={(e) => setJustificativa(e.target.value)}
              error={!!erros.justificativa}
              multiline
              minRows={4}
              slotProps={{ htmlInput: { maxLength: LIMITE_JUSTIFICATIVA } }}
              placeholder="Informe o motivo da mudança de situação..."
            />
          </CampoForm>

            {eGestao && (
            <Typography sx={{ fontSize: 12, color: cores.cinzaTexto, bgcolor: cores.fundoInfo, borderRadius: '6px', p: 1, mb: 2 }}>
              Como Gestão, a alteração é aplicada na hora e registrada no histórico do caso com seu nome,
              data e hora. Ao encerrar, o caso passa a ser somente leitura para o aluno.
            </Typography>
          )}

          {semDetalhes && <Alert severity="error" sx={{ mb: 2 }}>{mensagemDeErro(salvar.error)}</Alert>}

          <BotoesFormulario
            rotulo={eGestao ? 'Salvar' : 'Alterar'}
            rotuloEnviando={eGestao ? 'Salvando...' : 'Alterando...'}
            enviando={salvar.isPending}
            onCancelar={() => navigate(voltar)}
          />
        </Box>
      )}
    </>
  )
}