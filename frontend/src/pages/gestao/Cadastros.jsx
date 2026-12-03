import { useEffect, useState } from 'react'
import { Link as RouterLink, useSearchParams } from 'react-router-dom'
import { Alert, Box, Button, CircularProgress, TextField, Typography } from '@mui/material'
import SearchOutlined from '@mui/icons-material/SearchOutlined'
import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { listarAssistidos, listarUsuarios, semVazios } from '../../api/gestao'
import { cores } from '../../theme'
import { mascararCpf, mascararMatricula } from '../../utils/formatar'
import { mensagemDeErro } from '../../utils/erros'
import VoltarLink from '../../components/VoltarLink'
import TituloSecao from '../../components/TituloSecao'
import FiltroChips from '../../components/FiltroChips'
import CampoForm from '../../components/CampoForm'
import LinhaPessoa from './LinhaPessoa'

const ABAS = {
  assistidos: { singular: 'assistido', rotulo: 'Assistidos', placeholder: 'Nome, CPF ou e-mail...' },
  alunos: { singular: 'aluno', rotulo: 'Alunos', placeholder: 'Nome ou e-mail...' },
  professores: { singular: 'professor', rotulo: 'Professores', placeholder: 'Nome ou e-mail...' },
}

// Assistidos vêm de /assistidos; alunos e professores, de /usuarios?perfil=...
function buscar(aba, params) {
  if (aba === 'assistidos') return listarAssistidos(params)
  return listarUsuarios({ ...params, perfil: ABAS[aba].singular })
}

function detalhe(aba, pessoa) {
  const acesso = pessoa.ativo ? 'Ativo' : 'Acesso desabilitado'
  if (aba === 'assistidos') return `CPF ${mascararCpf(pessoa.cpf)} • ${acesso}`
  const periodo = pessoa.periodo ? ` • ${pessoa.periodo}º período` : ''
  return `Matrícula ${mascararMatricula(pessoa.matricula)}${periodo} • ${acesso}`
}

export default function Cadastros() {
  const [busca, setBusca] = useSearchParams()
  const aba = ABAS[busca.get('aba')] ? busca.get('aba') : 'assistidos'
  const [texto, setTexto] = useState('')
  const [q, setQ] = useState('')

  // Espera o usuário parar de digitar (300 ms) antes de consultar.
  useEffect(() => {
    const espera = setTimeout(() => setQ(texto.trim()), 300)
    return () => clearTimeout(espera)
  }, [texto])

  // Totais dos botões "Assistidos (31) / Alunos (14)...".
  const totalAssistidos = useQuery({ queryKey: ['cadastros', 'assistidos', 'total'], queryFn: () => buscar('assistidos', { por_pagina: 1 }) })
  const totalAlunos = useQuery({ queryKey: ['cadastros', 'alunos', 'total'], queryFn: () => buscar('alunos', { por_pagina: 1 }) })
  const totalProfessores = useQuery({ queryKey: ['cadastros', 'professores', 'total'], queryFn: () => buscar('professores', { por_pagina: 1 }) })
  const totais = { assistidos: totalAssistidos, alunos: totalAlunos, professores: totalProfessores }
  const params = semVazios({ q, por_pagina: 100 })
  const { data, isPending, error } = useQuery({
    queryKey: ['cadastros', aba, params],
    queryFn: () => buscar(aba, params),
    placeholderData: keepPreviousData,
  })

  const opcoes = Object.entries(ABAS).map(([chave, a]) => ({
    valor: chave,
    rotulo: `${a.rotulo} (${totais[chave].data?.total ?? 0})`,
  }))
  const singular = ABAS[aba].singular

  return (
    <>
      <VoltarLink para="/gestao">Voltar para a tela inicial</VoltarLink>
      <TituloSecao sx={{ mb: 0 }}>Cadastros</TituloSecao>
      <Typography sx={{ color: cores.cinzaTexto, fontSize: 14, mb: 1.5 }}>Pessoas habilitadas no sistema.</Typography>
      <FiltroChips
        opcoes={opcoes}
        valor={aba}
        onChange={(nova) => {
          setTexto('')
          setQ('')
          setBusca({ aba: nova }, { replace: true })
        }}
      />

      <Box sx={{ border: `1px solid ${cores.cinzaBorda}`, bgcolor: cores.branco, p: 2, my: 2 }}>
        <CampoForm rotulo="Buscar" icone={SearchOutlined}>
          <TextField value={texto} onChange={(e) => setTexto(e.target.value)} placeholder={ABAS[aba].placeholder} />
        </CampoForm>
      </Box>

      <Button
        component={RouterLink}
        to={`/gestao/cadastros/${singular}/novo`}
        fullWidth
        variant="contained"
        sx={{ minHeight: 52, borderRadius: '10px', fontSize: 18, mb: 2 }}
      >
        + Cadastrar {singular}
      </Button>

      {isPending && <CircularProgress size={24} />}
      {error && <Alert severity="error">{mensagemDeErro(error)}</Alert>}
      {data && (
        <Typography sx={{ color: cores.cinzaTexto, fontSize: 14, mb: 1.5 }}>
          Exibindo {data.itens.length} de {data.total} {ABAS[aba].rotulo.toLowerCase()}
        </Typography>
      )}
      {data?.itens.map((pessoa) => (
        <LinhaPessoa key={pessoa.id} nome={pessoa.nome} detalhe={detalhe(aba, pessoa)} />
      ))}
    </>
  )
}