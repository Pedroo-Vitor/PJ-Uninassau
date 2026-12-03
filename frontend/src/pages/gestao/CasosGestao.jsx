import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Alert, CircularProgress, TextField, Typography } from '@mui/material'
import SearchOutlined from '@mui/icons-material/SearchOutlined'
import CalendarMonthOutlined from '@mui/icons-material/CalendarMonthOutlined'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { listarCasos } from '../../api/casos'
import { semVazios } from '../../api/gestao'
import { cores } from '../../theme'
import { errosDeCampo, mensagemDeErro } from '../../utils/erros'
import VoltarLink from '../../components/VoltarLink'
import TituloSecao from '../../components/TituloSecao'
import FiltroChips from '../../components/FiltroChips'
import CartaoCaso from '../../components/CartaoCaso'
import CampoForm from '../../components/CampoForm'
import { CaixaFiltros, CampoPeriodo, SelectFiltro } from './Filtros'
import { usePessoas } from './usePessoas'

const VAZIO = { q: '', de: '', ate: '', aluno_id: '', professor_id: '' }
const POR_PAGINA = 50

export default function CasosGestao() {
  // ?vinculos=1 (atalho "Vínculos" da tela inicial): o botão do cartão leva aos vínculos.
  const [busca] = useSearchParams()
  const modoVinculos = busca.get('vinculos') === '1'

  const [situacao, setSituacao] = useState(undefined) // undefined = todos
  const [rascunho, setRascunho] = useState(VAZIO) // o que está digitado
  const [aplicados, setAplicados] = useState(VAZIO) // o que foi enviado com FILTRAR
  const campo = (nome) => ({
    value: rascunho[nome],
    onChange: (e) => setRascunho((f) => ({ ...f, [nome]: e.target.value })),
  })

  const alunos = usePessoas('aluno')
  const professores = usePessoas('professor')
  const params = semVazios({ ...aplicados, situacao, por_pagina: POR_PAGINA })
  const { data, isPending, error } = useQuery({
    queryKey: ['casos', params],
    queryFn: () => listarCasos(params),
    placeholderData: keepPreviousData,
  })
  const erros = errosDeCampo(error)
  const c = data?.contagens ?? {}
  const opcoes = [
    { valor: undefined, rotulo: `Todos (${c.todos ?? 0})` },
    { valor: 'em_andamento', rotulo: `Em andamento (${c.em_andamento ?? 0})` },
    { valor: 'pendente', rotulo: `Pendentes (${c.pendente ?? 0})` },
    { valor: 'encerrado', rotulo: `Encerrados (${c.encerrado ?? 0})` },
  ]
  const comoOpcoes = (lista) => (lista ?? []).map((u) => ({ valor: u.perfil_id, rotulo: u.nome }))

  return (
    <>
      <VoltarLink para="/gestao">Voltar para a tela inicial</VoltarLink>
      <TituloSecao sx={{ mb: 0 }}>{modoVinculos ? 'Vínculos' : 'Casos'}</TituloSecao>
      <Typography sx={{ color: cores.cinzaTexto, fontSize: 14, mb: 1.5 }}>
        {modoVinculos
          ? 'Escolha o caso para definir os alunos e o professor orientador.'
          : 'Todos os casos da Prática Jurídica.'}
      </Typography>
      <FiltroChips opcoes={opcoes} valor={situacao} onChange={setSituacao} />
      <div style={{ height: 16 }} />

      <CaixaFiltros
        onLimpar={() => {
          setRascunho(VAZIO)
          setAplicados(VAZIO)
        }}
        onFiltrar={() => setAplicados({ ...rascunho, q: rascunho.q.trim() })}
      >
        <CampoForm rotulo="Buscar" icone={SearchOutlined}>
          <TextField {...campo('q')} placeholder="Nº do processo, nome do caso ou assistido..." />
        </CampoForm>
        <CampoPeriodo
          icone={CalendarMonthOutlined}
          de={rascunho.de}
          ate={rascunho.ate}
          onDe={(v) => setRascunho((f) => ({ ...f, de: v }))}
          onAte={(v) => setRascunho((f) => ({ ...f, ate: v }))}
          erro={erros.de ?? erros.ate}
        />
        <SelectFiltro rotulo="Estudante responsável" icone={PersonOutlined} todos="Todos os estudantes"
          opcoes={comoOpcoes(alunos.data)} valor={rascunho.aluno_id} onChange={(v) => setRascunho((f) => ({ ...f, aluno_id: v }))} />
        <SelectFiltro rotulo="Professor orientador" icone={PersonOutlined} todos="Todos os professores"
          opcoes={comoOpcoes(professores.data)} valor={rascunho.professor_id} onChange={(v) => setRascunho((f) => ({ ...f, professor_id: v }))} />
      </CaixaFiltros>

      {isPending && <CircularProgress size={24} />}
      {error && !Object.keys(erros).length && <Alert severity="error">{mensagemDeErro(error)}</Alert>}
      {data && (
        <Typography sx={{ color: cores.cinzaTexto, fontSize: 14, mb: 1.5 }}>
          Exibindo {data.itens.length} de {data.total} casos
        </Typography>
      )}
      {data?.itens.map((caso) => (
        <CartaoCaso
          key={caso.id}
          caso={caso}
          mostrarAutor
          {...(modoVinculos && {
            para: `/gestao/casos/${caso.id}/vinculos`,
            rotuloBotao: 'Gerenciar vínculos',
          })}
        />
      ))}
    </>
  )
}