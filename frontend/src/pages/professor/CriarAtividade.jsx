import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { Alert, Box, CircularProgress, TextField } from '@mui/material'
import FolderOpenOutlined from '@mui/icons-material/FolderOpenOutlined'
import CalendarMonthOutlined from '@mui/icons-material/CalendarMonthOutlined'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { obterCaso } from '../../api/casos'
import { criarAtividade } from '../../api/acompanhamento'
import { HORA_LIMITE_ENTREGA } from '../../config/npj'
import { hojeLocal } from '../../utils/formatar'
import { errosDeCampo, mensagemDeErro } from '../../utils/erros'
import VoltarLink from '../../components/VoltarLink'
import CartaoInfo from '../../components/CartaoInfo'
import CampoForm from '../../components/CampoForm'
import BotoesFormulario from '../../components/BotoesFormulario'
import SeletorDestinatarios from '../../components/SeletorDestinatarios'

// Formulário com os mesmos campos que o aluno vê em "Visualizar atividade".
function Formulario({ caso, voltar }) {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  // Caso com um só aluno: ele já vem escolhido.
  const [alunos, setAlunos] = useState(() => (caso.alunos.length === 1 ? [caso.alunos[0].id] : []))
  const [form, setForm] = useState({ titulo: '', descricao: '', observacao: '', prazo: '' })

  const salvar = useMutation({
    mutationFn: () => criarAtividade(caso.id, { ...form, prazo: form.prazo || null, aluno_id: alunos[0] ?? null }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['atividades'] })
      queryClient.invalidateQueries({ queryKey: ['prazos'] })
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

  return (
    <Box
      component="form"
      noValidate
      onSubmit={(e) => {
        e.preventDefault()
        salvar.mutate()
      }}
    >
      <CampoForm rotulo="Título da atividade" erro={erros.titulo}>
        <TextField {...campo('titulo')} placeholder="Ex: Elaborar petição inicial" />
      </CampoForm>
      <CampoForm rotulo="Descrição da atividade" erro={erros.descricao}>
        <TextField
          {...campo('descricao')}
          multiline
          minRows={4}
          placeholder="Descreva o que o aluno deve fazer, os requisitos e o que deve ser entregue..."
        />
      </CampoForm>
      <CampoForm rotulo="Observação" alerta erro={erros.observacao}>
        <TextField
          {...campo('observacao')}
          multiline
          minRows={2}
          placeholder="Avisos importantes para o aluno (opcional)..."
          sx={{ '& .MuiOutlinedInput-notchedOutline': { borderColor: 'secondary.main' } }}
        />
      </CampoForm>
      <CampoForm
        rotulo="Prazo de entrega"
        icone={CalendarMonthOutlined}
        erro={erros.prazo}
        ajuda={`A entrega vale até às ${HORA_LIMITE_ENTREGA} do dia escolhido.`}
      >
        <TextField {...campo('prazo')} type="date" slotProps={{ htmlInput: { min: hojeLocal() } }} />
      </CampoForm>

      <SeletorDestinatarios
        alunos={caso.alunos}
        valor={alunos}
        onChange={setAlunos}
        multiplo={false}
        erro={erros.aluno_id}
      />

      <CartaoInfo icone={FolderOpenOutlined} rotulo="Caso" sx={{ mb: 3 }}>
        {caso.titulo} - {caso.assistido?.nome}
      </CartaoInfo>

      {semDetalhes && <Alert severity="error" sx={{ mb: 2 }}>{mensagemDeErro(salvar.error)}</Alert>}
      <BotoesFormulario
        rotulo="Criar"
        rotuloEnviando="Criando..."
        enviando={salvar.isPending}
        onCancelar={() => navigate(voltar)}
      />
    </Box>
  )
}

export default function CriarAtividade() {
  const { casoId } = useParams()
  const voltar = `/professor/casos/${casoId}/atividades`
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