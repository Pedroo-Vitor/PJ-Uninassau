import { useState } from 'react'
import { Link as RouterLink } from 'react-router-dom'
import { Alert, Box, CircularProgress, Link, Typography } from '@mui/material'
import CalendarMonthOutlined from '@mui/icons-material/CalendarMonthOutlined'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import PeopleOutlined from '@mui/icons-material/PeopleOutlined'
import FolderOpenOutlined from '@mui/icons-material/FolderOpenOutlined'
import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { listarCasos } from '../../api/casos'
import { listarAtendimentosGestao, semVazios } from '../../api/gestao'
import { cores } from '../../theme'
import { dataBr, hojeLocal, inicioDoMes } from '../../utils/formatar'
import { ROTULO_MODALIDADE } from '../../utils/situacao'
import { errosDeCampo, mensagemDeErro } from '../../utils/erros'
import VoltarLink from '../../components/VoltarLink'
import TituloSecao from '../../components/TituloSecao'
import CartaoNumero from '../../components/CartaoNumero'
import { CaixaFiltros, CampoPeriodo, SelectFiltro } from './Filtros'
import { usePessoas } from './usePessoas'

const POR_PAGINA = 50
const VAZIO = { de: '', ate: '', aluno_id: '', caso_id: '' }

function CartaoAtendimento({ a }) {
  return (
    <Box sx={{ border: `1px solid ${cores.cinzaBorda}`, bgcolor: cores.branco, p: 2, mb: 2 }}>
      <Typography sx={{ fontSize: 18 /* TAMANHO DA FONTE do assunto */, fontWeight: 700, color: '#000', mb: 0.75 }}>
        {a.assunto}
      </Typography>
      <Typography sx={{ fontSize: 14, color: cores.azul, fontWeight: 500 }}>
        Data: {dataBr(a.data)} • {a.hora_inicio}{a.hora_termino ? ` às ${a.hora_termino}` : ''}
      </Typography>
      <Typography sx={{ fontSize: 14, color: cores.azul, fontWeight: 500, mb: 1 }}>
        Modalidade: {ROTULO_MODALIDADE[a.modalidade] ?? a.modalidade ?? '—'}
      </Typography>
      <Typography sx={{ fontSize: 13, color: cores.cinzaTexto }}>Registrado por {a.registrado_por ?? '—'}</Typography>
      <Typography sx={{ fontSize: 13, color: cores.cinzaTexto }}>
        {a.caso ? `Caso: ${a.caso.titulo} - ${a.assistido?.nome}` : `Sem caso aberto - ${a.assistido?.nome}`}
      </Typography>
      {a.caso && (
        <Box sx={{ textAlign: 'right', mt: 1 }}>
          <Link component={RouterLink} to={`/gestao/casos/${a.caso.id}/atendimentos/${a.id}`} underline="none"
            sx={{ color: cores.vermelho, fontSize: 14 }}>
            Ver detalhes do atendimento →
          </Link>
        </Box>
      )}
    </Box>
  )
}

export default function HistoricoAtendimentos() {
  // Abre no mês atual, como o painel; LIMPAR mostra todo o histórico.
  const doMes = { ...VAZIO, de: inicioDoMes(), ate: hojeLocal() }
  const [rascunho, setRascunho] = useState(doMes)
  const [aplicados, setAplicados] = useState(doMes)
  const muda = (nome) => (valor) => setRascunho((f) => ({ ...f, [nome]: valor }))

  const alunos = usePessoas('aluno')
  const casos = useQuery({ queryKey: ['casos', { por_pagina: 100 }], queryFn: () => listarCasos({ por_pagina: 100 }) })
  const params = semVazios({ ...aplicados, por_pagina: POR_PAGINA })
  const { data, isPending, error } = useQuery({
    queryKey: ['atendimentos-gestao', params],
    queryFn: () => listarAtendimentosGestao(params),
    placeholderData: keepPreviousData,
  })
  const erros = errosDeCampo(error)

  return (
    <>
      <VoltarLink para="/gestao">Voltar para a tela inicial</VoltarLink>
      <TituloSecao sx={{ mb: 0 }}>Atendimentos</TituloSecao>
      <Typography sx={{ color: cores.cinzaTexto, fontSize: 14, mb: 1.5 }}>
        Histórico de atendimentos realizados pelos alunos e da triagem da equipe.
      </Typography>

      <CaixaFiltros onLimpar={() => { setRascunho(VAZIO); setAplicados(VAZIO) }} onFiltrar={() => setAplicados(rascunho)}>
        <CampoPeriodo icone={CalendarMonthOutlined} de={rascunho.de} ate={rascunho.ate}
          onDe={muda('de')} onAte={muda('ate')} erro={erros.de ?? erros.ate} />
        <SelectFiltro rotulo="Estudante responsável" icone={PersonOutlined} todos="Todos os estudantes"
          opcoes={(alunos.data ?? []).map((u) => ({ valor: u.perfil_id, rotulo: u.nome }))}
          valor={rascunho.aluno_id} onChange={muda('aluno_id')} />
        <SelectFiltro rotulo="Caso" icone={FolderOpenOutlined} todos="Todos os casos"
          opcoes={(casos.data?.itens ?? []).map((c) => ({ valor: c.id, rotulo: `${c.titulo} - ${c.assistido?.nome}` }))}
          valor={rascunho.caso_id} onChange={muda('caso_id')} />
      </CaixaFiltros>

      <Box sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 1.5, mb: 2 }}>
        <CartaoNumero icone={PeopleOutlined} rotulo="No período" valor={data?.resumo.total} />
        <CartaoNumero icone={PersonOutlined} rotulo="Alunos atuando" valor={data?.resumo.alunos_atuando} />
      </Box>

      {isPending && <CircularProgress size={24} />}
      {error && !Object.keys(erros).length && <Alert severity="error">{mensagemDeErro(error)}</Alert>}
      {data && (
        <Typography sx={{ color: cores.cinzaTexto, fontSize: 14, mb: 1.5 }}>
          Do mais recente ao mais antigo
          {data.total > data.itens.length ? ` (exibindo ${data.itens.length} de ${data.total})` : ''}
        </Typography>
      )}
      {data?.itens.length === 0 && (
        <Typography sx={{ color: cores.cinzaTexto, fontSize: 13 }}>Nenhum atendimento no período.</Typography>
      )}
      {data?.itens.map((a) => <CartaoAtendimento key={a.id} a={a} />)}
    </>
  )
}