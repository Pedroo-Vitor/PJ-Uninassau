import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { Alert, Box, CircularProgress, TextField } from '@mui/material'
import FolderOpenOutlined from '@mui/icons-material/FolderOpenOutlined'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { obterCaso } from '../../api/casos'
import { registrarOrientacao } from '../../api/acompanhamento'
import { errosDeCampo, mensagemDeErro } from '../../utils/erros'
import VoltarLink from '../../components/VoltarLink'
import CartaoInfo from '../../components/CartaoInfo'
import CampoForm from '../../components/CampoForm'
import BotoesFormulario from '../../components/BotoesFormulario'
import SeletorDestinatarios from '../../components/SeletorDestinatarios'

function Formulario({ caso, voltar }) {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  // Começa com todos os alunos do caso; o professor remove quem não deve receber.
  const [alunos, setAlunos] = useState(() => caso.alunos.map((a) => a.id))
  const [form, setForm] = useState({ titulo: '', texto: '' })
  const [erroDestinatario, setErroDestinatario] = useState('')

  const salvar = useMutation({
    mutationFn: () => registrarOrientacao(caso.id, { ...form, aluno_ids: alunos }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['orientacoes'] })
      navigate(voltar)
    },
  })
  const erros = errosDeCampo(salvar.error)
  const semDetalhes = salvar.isError && Object.keys(erros).length === 0
  const campo = (nome) => ({
    value: form[nome],
    onChange: (e) => setForm((f) => ({ ...f, [nome]: e.target.value })),
    error: !!erros[nome],
  })

  function enviar(e) {
    e.preventDefault()
    // Lista vazia no backend significa "todos"; aqui exigimos a escolha explícita.
    if (caso.alunos.length > 0 && alunos.length === 0) {
      setErroDestinatario('Adicione ao menos um destinatário.')
      return
    }
    setErroDestinatario('')
    salvar.mutate()
  }

  return (
    <Box component="form" noValidate onSubmit={enviar}>
      <CampoForm rotulo="Assunto da orientação" erro={erros.titulo}>
        <TextField {...campo('titulo')} placeholder="Ex: Revisar fundamentos legais da petição inicial" />
      </CampoForm>
      <CampoForm rotulo="Orientação do professor" erro={erros.texto}>
        <TextField
          {...campo('texto')}
          multiline
          minRows={6}
          placeholder="Escreva a orientação, os pontos a revisar e as dicas para o aluno..."
        />
      </CampoForm>

      <SeletorDestinatarios
        alunos={caso.alunos}
        valor={alunos}
        onChange={setAlunos}
        erro={erroDestinatario || erros.aluno_ids}
      />

      <CartaoInfo icone={FolderOpenOutlined} rotulo="Caso" sx={{ mb: 3 }}>
        {caso.titulo} - {caso.assistido?.nome}
      </CartaoInfo>

      {semDetalhes && <Alert severity="error" sx={{ mb: 2 }}>{mensagemDeErro(salvar.error)}</Alert>}
      <BotoesFormulario
        rotulo="Registrar"
        rotuloEnviando="Registrando..."
        enviando={salvar.isPending}
        onCancelar={() => navigate(voltar)}
      />
    </Box>
  )
}

export default function RegistrarOrientacao() {
  const { casoId } = useParams()
  const voltar = `/professor/casos/${casoId}/orientacoes`
  const { data: caso, isPending, error } = useQuery({ queryKey: ['caso', casoId], queryFn: () => obterCaso(casoId) })

  return (
    <>
      <VoltarLink para={voltar}>Voltar</VoltarLink>
      {isPending && <CircularProgress size={24} />}
      {error && <Alert severity="error">{mensagemDeErro(error, 'Caso não encontrado.')}</Alert>}
      {caso && <Formulario caso={caso} voltar={voltar} />}
    </>
  )
}