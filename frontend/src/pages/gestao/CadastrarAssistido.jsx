import { useState } from 'react'
import { Link as RouterLink, useNavigate } from 'react-router-dom'
import { Alert, Box, Button, MenuItem, TextField, Typography } from '@mui/material'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import BadgeOutlined from '@mui/icons-material/BadgeOutlined'
import CalendarMonthOutlined from '@mui/icons-material/CalendarMonthOutlined'
import PhoneOutlined from '@mui/icons-material/PhoneOutlined'
import MailOutlined from '@mui/icons-material/MailOutlined'
import PlaceOutlined from '@mui/icons-material/PlaceOutlined'
import LocalOfferOutlined from '@mui/icons-material/LocalOfferOutlined'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { criarAssistido, semVazios } from '../../api/gestao'
import { cores } from '../../theme'
import { UFS } from '../../config/gestao'
import { errosDeCampo, mensagemDeErro } from '../../utils/erros'
import VoltarLink from '../../components/VoltarLink'
import CampoForm from '../../components/CampoForm'
import BotoesFormulario from '../../components/BotoesFormulario'
import SenhaProvisoria from './SenhaProvisoria'

const INICIAL = {
  nome: '', cpf: '', data_nascimento: '', telefone: '', email: '',
  endereco: '', cidade: '', uf: 'PB', observacoes: '',
}

export default function CadastrarAssistido() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const voltar = '/gestao/cadastros?aba=assistidos'
  const [form, setForm] = useState(INICIAL)

  const salvar = useMutation({
    mutationFn: () => criarAssistido(semVazios(form)), // campos vazios não vão (são opcionais)
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['cadastros'] })
      window.scrollTo(0, 0)
    },
  })
  const erros = errosDeCampo(salvar.error)
  const semDetalhes = salvar.isError && Object.keys(erros).length === 0
  const campo = (nome) => ({
    value: form[nome],
    onChange: (e) => setForm((f) => ({ ...f, [nome]: e.target.value })),
    error: !!erros[nome],
  })

  if (salvar.isSuccess) {
    const { assistido, senha_temporaria: senha } = salvar.data
    return (
      <>
        <VoltarLink para={voltar}>Voltar para os cadastros</VoltarLink>
        <SenhaProvisoria
          titulo="Assistido cadastrado"
          texto={`${assistido.nome} acessa o portal com o CPF ${assistido.cpf} e a senha provisória abaixo, que deverá ser trocada no primeiro acesso.`}
          senha={senha}
        />
        <Button component={RouterLink} to={`/gestao/atendimentos/novo?assistido_id=${assistido.id}`}
          fullWidth variant="contained" sx={{ minHeight: 52, fontSize: 16, mb: 1.5 }}>
          Registrar atendimento inicial
        </Button>
        <Button component={RouterLink} to={voltar} fullWidth variant="outlined" sx={{ minHeight: 52, fontSize: 16 }}>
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
            Cadastrar assistido
          </Typography>
          <CampoForm rotulo="Nome completo" icone={PersonOutlined} erro={erros.nome}>
            <TextField {...campo('nome')} placeholder="Ex: Maria da Silva Souza" />
          </CampoForm>
          <CampoForm rotulo="CPF" icone={BadgeOutlined} erro={erros.cpf}>
            <TextField {...campo('cpf')} placeholder="000.000.000-00" slotProps={{ htmlInput: { inputMode: 'numeric', maxLength: 14 } }} />
          </CampoForm>
          <CampoForm rotulo="Data de nascimento" icone={CalendarMonthOutlined} erro={erros.data_nascimento}>
            <TextField {...campo('data_nascimento')} type="date" />
          </CampoForm>
          <CampoForm rotulo="Telefone" icone={PhoneOutlined} erro={erros.telefone}>
            <TextField {...campo('telefone')} placeholder="(83) 90000-0000" slotProps={{ htmlInput: { inputMode: 'tel' } }} />
          </CampoForm>
          <CampoForm rotulo="E-mail" icone={MailOutlined} erro={erros.email}>
            <TextField {...campo('email')} type="email" placeholder="nome@email.com" />
          </CampoForm>
          <CampoForm rotulo="Endereço" icone={PlaceOutlined} erro={erros.endereco}>
            <TextField {...campo('endereco')} placeholder="Rua, número, bairro" />
          </CampoForm>
          <Box sx={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 1.5 }}>
            <CampoForm rotulo="Cidade" erro={erros.cidade}>
              <TextField {...campo('cidade')} placeholder="João Pessoa" />
            </CampoForm>
            <CampoForm rotulo="UF" erro={erros.uf}>
              <TextField {...campo('uf')} select>
                {UFS.map((uf) => <MenuItem key={uf} value={uf}>{uf}</MenuItem>)}
              </TextField>
            </CampoForm>
          </Box>
          <CampoForm rotulo="Observações" icone={LocalOfferOutlined} erro={erros.observacoes}>
            <TextField {...campo('observacoes')} multiline minRows={2} placeholder="Informações relevantes sobre o assistido (opcional)..." />
          </CampoForm>
          <Typography sx={{ fontSize: 12, color: cores.cinzaTexto, bgcolor: cores.fundoInfo, borderRadius: '6px', p: 1 }}>
            O assistido acessa o portal com o CPF e uma senha provisória, que deverá ser trocada no primeiro
            acesso. Ele não abre casos: a equipe registra o atendimento inicial e decide sobre a abertura.
          </Typography>
        </Box>

        {semDetalhes && <Alert severity="error" sx={{ mb: 2 }}>{mensagemDeErro(salvar.error)}</Alert>}
        <BotoesFormulario rotulo="Cadastrar" rotuloEnviando="Cadastrando..." enviando={salvar.isPending}
          onCancelar={() => navigate(voltar)} />
      </Box>
    </>
  )
}