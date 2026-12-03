import { useState } from 'react'
import { Link as RouterLink, Navigate, useNavigate, useParams } from 'react-router-dom'
import { Alert, Box, Button, MenuItem, Radio, TextField, Typography } from '@mui/material'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import BadgeOutlined from '@mui/icons-material/BadgeOutlined'
import MailOutlined from '@mui/icons-material/MailOutlined'
import FlagOutlined from '@mui/icons-material/FlagOutlined'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { atualizarUsuario, criarUsuario, semVazios } from '../../api/gestao'
import { cores } from '../../theme'
import { PERIODOS_CURSO } from '../../config/gestao'
import { errosDeCampo, mensagemDeErro } from '../../utils/erros'
import VoltarLink from '../../components/VoltarLink'
import CampoForm from '../../components/CampoForm'
import BotoesFormulario from '../../components/BotoesFormulario'
import SenhaProvisoria from './SenhaProvisoria'

const TEXTOS = {
  aluno: {
    titulo: 'Cadastrar aluno', aba: 'alunos', nome: 'Ex: Lucas Almeida de Souza', matricula: 'Ex: 03120041',
    email: 'nome@aluno.uninassau.edu.br',
    aviso: 'O vínculo com casos e professor orientador é feito depois, na tela Vincular ao caso.',
  },
  professor: {
    titulo: 'Cadastrar professor', aba: 'professores', nome: 'Ex: Roberto Guimarães Lima', matricula: 'Ex: 03120069',
    email: 'nome@uninassau.edu.br',
    aviso: 'O professor só consulta casos, atendimentos e atividades dos casos em que for vinculado como orientador.',
  },
}

function OpcaoAcesso({ rotulo, ativa, onEscolher }) {
  return (
    <Box
      component="label"
      sx={{
        display: 'flex', alignItems: 'center', gap: 1, px: 1, mb: 1, cursor: 'pointer',
        border: `1px solid ${ativa ? cores.azul : cores.cinzaBorda}`, borderRadius: '10px',
        bgcolor: ativa ? cores.azulClaro : cores.branco,
      }}
    >
      <Radio checked={ativa} onChange={onEscolher} size="small" sx={{ color: cores.azul, '&.Mui-checked': { color: cores.azul } }} />
      <Typography sx={{ fontSize: 15, fontWeight: 700, color: cores.azul }}>{rotulo}</Typography>
    </Box>
  )
}

export default function CadastrarEquipe() {
  const { perfil } = useParams()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const textos = TEXTOS[perfil]
  const voltar = `/gestao/cadastros?aba=${textos?.aba ?? 'alunos'}`
  const [form, setForm] = useState({ nome: '', matricula: '', email: '', periodo: '' })
  const [habilitado, setHabilitado] = useState(true)

  const salvar = useMutation({
    mutationFn: async () => {
      const resposta = await criarUsuario(semVazios({ ...form, perfil, periodo: perfil === 'aluno' ? form.periodo : '' }))
      // O cadastro nasce ativo; "Desabilitado" é aplicado logo em seguida.
      if (!habilitado) await atualizarUsuario(resposta.usuario.id, { ativo: false })
      return resposta
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['cadastros'] })
      queryClient.invalidateQueries({ queryKey: ['usuarios'] })
    },
  })
  const erros = errosDeCampo(salvar.error)
  const semDetalhes = salvar.isError && Object.keys(erros).length === 0
  const campo = (nome) => ({
    value: form[nome],
    onChange: (e) => setForm((f) => ({ ...f, [nome]: e.target.value })),
    error: !!erros[nome],
  })

  if (!textos) return <Navigate to="/gestao/cadastros" replace />

  if (salvar.isSuccess) {
    const { usuario, senha_temporaria: senha } = salvar.data
    return (
      <>
        <VoltarLink para={voltar}>Voltar para os cadastros</VoltarLink>
        <SenhaProvisoria
          titulo={`${perfil === 'aluno' ? 'Aluno' : 'Professor'} cadastrado`}
          texto={`${usuario.nome} acessa o portal com a matrícula ${usuario.matricula} e a senha provisória abaixo.${habilitado ? '' : ' O acesso ficou desabilitado.'}`}
          senha={senha}
        />
        <Button component={RouterLink} to={voltar} fullWidth variant="contained" sx={{ minHeight: 52, fontSize: 16 }}>
          Voltar para os cadastros
        </Button>
      </>
    )
  }

  return (
    <>
      <VoltarLink para={voltar}>Voltar</VoltarLink>
      <Box
        component="form"
        noValidate
        onSubmit={(e) => {
          e.preventDefault()
          salvar.mutate()
        }}
      >
        <Box sx={{ border: `1px solid ${cores.cinzaBorda}`, bgcolor: cores.branco, p: 2, mb: 3 }}>
          <Typography component="h2" sx={{ color: cores.azul, fontSize: 22, fontWeight: 700, mb: 2 }}>
            {textos.titulo}
          </Typography>
          <CampoForm rotulo="Nome completo" icone={PersonOutlined} erro={erros.nome}>
            <TextField {...campo('nome')} placeholder={textos.nome} />
          </CampoForm>
          <CampoForm rotulo="Matrícula" icone={BadgeOutlined} erro={erros.matricula}>
            <TextField {...campo('matricula')} placeholder={textos.matricula} />
          </CampoForm>
          <CampoForm rotulo="E-mail institucional" icone={MailOutlined} erro={erros.email}>
            <TextField {...campo('email')} type="email" placeholder={textos.email} />
          </CampoForm>
          {perfil === 'aluno' && (
            <CampoForm rotulo="Período / semestre" icone={FlagOutlined} erro={erros.periodo}>
              <TextField {...campo('periodo')} select>
                <MenuItem value="">Selecione</MenuItem>
                {PERIODOS_CURSO.map((p) => <MenuItem key={p} value={p}>{p}º período</MenuItem>)}
              </TextField>
            </CampoForm>
          )}
          <CampoForm rotulo="Acesso ao sistema" icone={PersonOutlined}>
            <OpcaoAcesso rotulo="Habilitado" ativa={habilitado} onEscolher={() => setHabilitado(true)} />
            <OpcaoAcesso rotulo="Desabilitado" ativa={!habilitado} onEscolher={() => setHabilitado(false)} />
          </CampoForm>
          <Typography sx={{ fontSize: 12, color: cores.cinzaTexto, bgcolor: cores.fundoInfo, borderRadius: '6px', p: 1 }}>
            {textos.aviso}
          </Typography>
        </Box>

        {semDetalhes && <Alert severity="error" sx={{ mb: 2 }}>{mensagemDeErro(salvar.error)}</Alert>}
        <BotoesFormulario rotulo="Cadastrar" rotuloEnviando="Cadastrando..." enviando={salvar.isPending}
          onCancelar={() => navigate(voltar)} />
      </Box>
    </>
  )
}