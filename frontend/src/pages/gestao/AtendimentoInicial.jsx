import { useEffect, useState } from 'react'
import { Link as RouterLink, useNavigate, useSearchParams } from 'react-router-dom'
import { Alert, Autocomplete, Box, Link, MenuItem, Radio, TextField, Typography } from '@mui/material'
import SearchOutlined from '@mui/icons-material/SearchOutlined'
import CalendarMonthOutlined from '@mui/icons-material/CalendarMonthOutlined'
import AccessTimeOutlined from '@mui/icons-material/AccessTimeOutlined'
import PlaceOutlined from '@mui/icons-material/PlaceOutlined'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import FolderOpenOutlined from '@mui/icons-material/FolderOpenOutlined'
import LocalOfferOutlined from '@mui/icons-material/LocalOfferOutlined'
import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { abrirCaso, listarAssistidos, obterAssistido, registrarAtendimentoInicial, semVazios } from '../../api/gestao'
import { useAuth } from '../../auth/useAuth'
import { cores } from '../../theme'
import { AREAS_JURIDICAS } from '../../config/gestao'
import { MODALIDADES } from '../../utils/situacao'
import { hojeLocal, mascararCpf } from '../../utils/formatar'
import { errosDeCampo, mensagemDeErro } from '../../utils/erros'
import VoltarLink from '../../components/VoltarLink'
import CartaoInfo from '../../components/CartaoInfo'
import CampoForm from '../../components/CampoForm'
import BotoesFormulario from '../../components/BotoesFormulario'

const rotuloAssistido = (a) => `${a.nome} • CPF ${mascararCpf(a.cpf)}`

// Busca do assistido por nome ou CPF (consulta o backend enquanto digita).
function BuscaAssistido({ valor, onChange, erro }) {
  const [texto, setTexto] = useState('') // o que aparece no campo
  const [digitado, setDigitado] = useState('') // o que a pessoa digitou (vai para a busca)
  const [q, setQ] = useState('')
  useEffect(() => {
    const espera = setTimeout(() => setQ(digitado.trim()), 300)
    return () => clearTimeout(espera)
  }, [digitado])
  const { data, isFetching } = useQuery({
    queryKey: ['cadastros', 'assistidos', 'busca', q],
    queryFn: () => listarAssistidos(semVazios({ q, ativo: true, por_pagina: 10 })),
    placeholderData: keepPreviousData,
  })
  return (
    <Autocomplete
      value={valor}
      onChange={(_e, novo) => onChange(novo)}
      inputValue={texto}
      onInputChange={(_e, novo, motivo) => {
        setTexto(novo)
        if (motivo === 'input' || motivo === 'clear') setDigitado(motivo === 'clear' ? '' : novo)
      }}
      options={data?.itens ?? []}
      filterOptions={(x) => x} // o filtro é feito no backend
      getOptionLabel={rotuloAssistido}
      isOptionEqualToValue={(a, b) => a.id === b.id}
      loading={isFetching}
      noOptionsText="Nenhum assistido encontrado."
      loadingText="Buscando..."
      renderInput={(params) => <TextField {...params} error={!!erro} placeholder="Buscar por nome ou CPF..." />}
    />
  )
}

export default function AtendimentoInicial() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const { user } = useAuth()
  const [busca] = useSearchParams()
  const idInicial = busca.get('assistido_id')

  const [escolhido, setEscolhido] = useState(undefined) // undefined = ainda não mexeu na busca
  const [form, setForm] = useState({
    assunto: '', descricao: '', data: hojeLocal(), hora_inicio: '', hora_termino: '',
    modalidade: 'presencial', local: '',
  })
  const [abrir, setAbrir] = useState(true)
  const [caso, setCaso] = useState({ titulo: '', area: '', numero_processo: '', forum_vara: '', descricao: '' })
  // Se o atendimento foi gravado e só a abertura falhou, a nova tentativa não duplica o atendimento.
  const [atendimentoCriado, setAtendimentoCriado] = useState(null)

  // Vindo do "Registrar atendimento inicial" após cadastrar um assistido: já preenche.
  const preSelecionado = useQuery({
    queryKey: ['assistido', idInicial],
    queryFn: () => obterAssistido(idInicial),
    enabled: !!idInicial,
  })
  const assistido = escolhido === undefined ? (preSelecionado.data ?? null) : escolhido

  const salvar = useMutation({
    mutationFn: async () => {
      let atendimento = atendimentoCriado
      if (!atendimento) {
        atendimento = await registrarAtendimentoInicial({ ...form, assistido_id: assistido?.id ?? null })
        setAtendimentoCriado(atendimento)
      }
      if (!abrir) return { atendimento }
      try {
        const novo = await abrirCaso(semVazios({ ...caso, atendimento_id: atendimento.id }))
        return { atendimento, caso: novo }
      } catch (erro) {
        erro.etapa = 'caso'
        throw erro
      }
    },
    onSuccess: ({ caso: novo }) => {
      queryClient.invalidateQueries({ queryKey: ['atendimentos-gestao'] })
      queryClient.invalidateQueries({ queryKey: ['casos'] })
      queryClient.invalidateQueries({ queryKey: ['dashboard'] })
      navigate(novo ? `/gestao/casos/${novo.id}/vinculos` : '/gestao/atendimentos')
    },
  })
  const etapaCaso = salvar.error?.etapa === 'caso'
  const errosAt = etapaCaso ? {} : errosDeCampo(salvar.error)
  const errosCaso = etapaCaso ? errosDeCampo(salvar.error) : {}
  const semDetalhes = salvar.isError && Object.keys(etapaCaso ? errosCaso : errosAt).length === 0

  const campo = (nome) => ({
    value: form[nome],
    onChange: (e) => setForm((f) => ({ ...f, [nome]: e.target.value })),
    error: !!errosAt[nome],
    disabled: !!atendimentoCriado,
  })
  const campoCaso = (nome) => ({
    value: caso[nome],
    onChange: (e) => setCaso((c) => ({ ...c, [nome]: e.target.value })),
    error: !!errosCaso[nome],
  })

  return (
    <>
      <VoltarLink para="/gestao">Voltar</VoltarLink>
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
            Atendimento inicial
          </Typography>
          {atendimentoCriado && (
            <Alert severity="info" sx={{ mb: 2 }}>
              Atendimento já registrado. Corrija os dados do caso e toque em Registrar de novo.
            </Alert>
          )}

          <CampoForm rotulo="Assistido" icone={SearchOutlined} erro={errosAt.assistido_id}>
            {atendimentoCriado ? (
              <TextField value={assistido ? rotuloAssistido(assistido) : ''} disabled />
            ) : (
              <BuscaAssistido valor={assistido} onChange={setEscolhido} erro={errosAt.assistido_id} />
            )}
            <Link component={RouterLink} to="/gestao/cadastros/assistido/novo" underline="none"
              sx={{ display: 'inline-block', mt: 0.75, color: cores.vermelho, fontSize: 13, fontWeight: 700 }}>
              + Cadastrar novo assistido
            </Link>
          </CampoForm>

          <CampoForm rotulo="Assunto do atendimento" erro={errosAt.assunto}>
            <TextField {...campo('assunto')} placeholder="Ex: Orientações sobre pensão alimentícia..." />
          </CampoForm>
          <CampoForm rotulo="Descrição do atendimento" erro={errosAt.descricao}>
            <TextField {...campo('descricao')} multiline minRows={3} placeholder="Descreva a demanda apresentada e as informações relevantes..." />
          </CampoForm>
          <CampoForm rotulo="Data do atendimento" icone={CalendarMonthOutlined} erro={errosAt.data}>
            <TextField {...campo('data')} type="date" slotProps={{ htmlInput: { max: hojeLocal() } }} />
          </CampoForm>
          <CampoForm rotulo="Horário" icone={AccessTimeOutlined} erro={errosAt.hora_inicio ?? errosAt.hora_termino}>
            <Box sx={{ display: 'grid', gap: 1.5 }}>
              <TextField {...campo('hora_inicio')} type="time" label="Início" error={!!errosAt.hora_inicio}
                slotProps={{ inputLabel: { shrink: true } }} />
              <TextField {...campo('hora_termino')} type="time" label="Término" error={!!errosAt.hora_termino}
                slotProps={{ inputLabel: { shrink: true } }} />
            </Box>
          </CampoForm>
          <CampoForm rotulo="Modalidade" icone={PlaceOutlined} erro={errosAt.modalidade}>
            <TextField {...campo('modalidade')} select>
              {MODALIDADES.map((m) => <MenuItem key={m.valor} value={m.valor}>{m.rotulo}</MenuItem>)}
            </TextField>
          </CampoForm>
          <CampoForm rotulo="Local do atendimento" erro={errosAt.local}>
            <TextField {...campo('local')} placeholder="UNINASSAU - sala 401, Google Meet..." />
          </CampoForm>
          <CartaoInfo icone={PersonOutlined} rotulo="Registrado por" sx={{ mb: 3 }}>{user.nome} (Gestão)</CartaoInfo>

          <Box sx={{ borderTop: `1px solid ${cores.cinzaBorda}`, pt: 2 }}>
            <Typography component="h3" sx={{ color: cores.azul, fontSize: 20, fontWeight: 700, mb: 1.5 }}>
              Abertura do caso
            </Typography>
            <CampoForm rotulo="Abrir caso a partir deste atendimento?" icone={FolderOpenOutlined}>
              {[
                { valor: true, rotulo: 'Sim, abrir caso agora' },
                { valor: false, rotulo: 'Não, apenas registrar o atendimento' },
              ].map((opcao) => (
                <Box
                  key={opcao.rotulo}
                  component="label"
                  sx={{
                    display: 'flex', alignItems: 'center', gap: 1, px: 1, mb: 1, cursor: 'pointer',
                    border: `1px solid ${abrir === opcao.valor ? cores.azul : cores.cinzaBorda}`,
                    borderRadius: '10px', bgcolor: abrir === opcao.valor ? cores.azulClaro : cores.branco,
                  }}
                >
                  <Radio checked={abrir === opcao.valor} onChange={() => setAbrir(opcao.valor)} size="small"
                    sx={{ color: cores.azul, '&.Mui-checked': { color: cores.azul } }} />
                  <Typography sx={{ fontSize: 14, fontWeight: 700, color: cores.azul }}>{opcao.rotulo}</Typography>
                </Box>
              ))}
            </CampoForm>

            {abrir && (
              <>
                <CampoForm rotulo="Nome do caso" erro={errosCaso.titulo}>
                  <TextField {...campoCaso('titulo')} placeholder="Ex: Ação de Alimentos e Guarda" />
                </CampoForm>
                <CampoForm rotulo="Área jurídica" icone={LocalOfferOutlined} erro={errosCaso.area}>
                  <TextField {...campoCaso('area')} select>
                    <MenuItem value="">Selecione</MenuItem>
                    {AREAS_JURIDICAS.map((a) => <MenuItem key={a} value={a}>{a}</MenuItem>)}
                  </TextField>
                </CampoForm>
                <CampoForm rotulo="Ação / Objeto (opcional)" erro={errosCaso.descricao}>
                  <TextField {...campoCaso('descricao')} multiline minRows={2} placeholder="Resumo do que será pedido no caso..." />
                </CampoForm>
                <CampoForm rotulo="Nº do processo (se houver)" erro={errosCaso.numero_processo}>
                  <TextField {...campoCaso('numero_processo')} placeholder="0000000-00.0000.0.00.0000" />
                </CampoForm>
                <CampoForm rotulo="Fórum / Vara" erro={errosCaso.forum_vara}>
                  <TextField {...campoCaso('forum_vara')} placeholder="Ex: Vara de Família da Comarca de João Pessoa/PB" />
                </CampoForm>
                <Typography sx={{ fontSize: 12, color: cores.cinzaTexto, bgcolor: cores.fundoInfo, borderRadius: '6px', p: 1 }}>
                  Após registrar, você será levado(a) à tela Vincular ao caso para escolher os alunos e o professor
                  orientador.
                </Typography>
              </>
            )}
          </Box>
        </Box>

        {semDetalhes && <Alert severity="error" sx={{ mb: 2 }}>{mensagemDeErro(salvar.error)}</Alert>}
        <BotoesFormulario rotulo="Registrar" rotuloEnviando="Registrando..." enviando={salvar.isPending}
          onCancelar={() => navigate('/gestao')} />
      </Box>
    </>
  )
}