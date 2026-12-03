import { Link as RouterLink, Navigate, useParams } from 'react-router-dom'
import { Alert, Box, CircularProgress } from '@mui/material'
import { useQuery } from '@tanstack/react-query'
import { obterCaso } from '../../api/casos'
import { usePortal } from '../../auth/usePortal'
import { cores } from '../../theme'
import { mensagemDeErro } from '../../utils/erros'
import VoltarLink from '../../components/VoltarLink'
import VisaoGeral from './VisaoGeral'
import AbaAtendimentos from './AbaAtendimentos'
import AbaAtividades from './AbaAtividades'
import AbaOrientacoes from './AbaOrientacoes'
import AbaEventos from './AbaEventos'
import AbaDocumentos from './AbaDocumentos'
import BotaoSituacao from '../professor/BotaoSituacao'
import ResumoCasoGestao from '../gestao/ResumoCasoGestao'

const ABAS_ALUNO = [
  { id: 'visao-geral', rotulo: 'Visão Geral' },
  { id: 'eventos', rotulo: 'Eventos' },
  { id: 'atendimentos', rotulo: 'Atendimentos' },
  { id: 'documentos', rotulo: 'Documentos' },
  { id: 'atividades', rotulo: 'Atividades' },
  { id: 'orientacoes', rotulo: 'Orientações' },
]
// A pessoa atendida e a gestão não veem atividades nem orientações (são do aluno e do professor).
const ABAS_ASSISTIDO = ABAS_ALUNO.filter((a) => !['atividades', 'orientacoes'].includes(a.id))

export default function DetalheCaso() {
  const { casoId, aba = 'visao-geral' } = useParams()
  const { base, eAssistido, eProfessor, eGestao } = usePortal()
  const abas = eAssistido || eGestao ? ABAS_ASSISTIDO : ABAS_ALUNO // gestão: Visão geral, Eventos, Atendimentos, Documentos
  const { data: caso, isPending, error } = useQuery({
    queryKey: ['caso', casoId],
    queryFn: () => obterCaso(casoId),
  })
  const aberto = caso?.situacao !== 'encerrado'

  if (!abas.some((a) => a.id === aba)) {
    return <Navigate to={`${base}/casos/${casoId}`} replace />
  }

  return (
    <>
      <VoltarLink para={`${base}/casos`}>{eGestao ? 'Voltar para os casos' : 'Voltar para meus casos'}</VoltarLink>

      <Box sx={{ display: 'flex', gap: 0.75, overflowX: 'auto', mb: 3 }}>
        {abas.map((a) => {
          const ativa = a.id === aba
          return (
            <Box
              key={a.id}
              component={RouterLink}
              to={`${base}/casos/${casoId}/${a.id}`}
              replace
              sx={{
                flex: '1 0 auto',
                px: 1,
                py: 0.75,
                textAlign: 'center',
                textDecoration: 'none',
                fontSize: 10, // TAMANHO DA FONTE das abas
                fontWeight: 700,
                color: ativa ? cores.branco : '#000', // COR do texto das abas
                bgcolor: ativa ? cores.azul : cores.branco, // COR de fundo das abas
                border: `1px solid ${cores.cinzaBorda}`,
              }}
            >
              {a.rotulo}
            </Box>
          )
        })}
      </Box>

      {isPending && <CircularProgress size={24} />}
      {error && <Alert severity="error">{mensagemDeErro(error, 'Caso não encontrado.')}</Alert>}
      {caso && aba === 'visao-geral' && <VisaoGeral caso={caso} />}
      {caso && aba === 'visao-geral' && eProfessor && (
        <BotaoSituacao caso={caso} para={`${base}/casos/${casoId}/situacao`} />
      )}
      {caso && aba === 'visao-geral' && eGestao && <ResumoCasoGestao caso={caso} />}
      {caso && aba === 'atendimentos' && (
        // A gestão só registra o atendimento inicial (fora do caso).
        <AbaAtendimentos casoId={casoId} podeRegistrar={!eAssistido && !eGestao && aberto} />
      )}
      {caso && aba === 'eventos' && (
        <AbaEventos casoId={casoId} titulo="Próximos eventos" corTitulo={cores.vermelho} fixa="proximos" />
      )}
      {caso && aba === 'atividades' && (
        <AbaAtividades casoId={casoId} titulo="Atividades" podeCriar={eProfessor && aberto} />
      )}
      {caso && aba === 'orientacoes' && (
        <AbaOrientacoes
          casoId={casoId}
          titulo="Orientações do professor(a)"
          comTotal
          podeRegistrar={eProfessor && aberto}
        />
      )}
      {caso && aba === 'documentos' && (
        // Professor e gestão só consultam (o backend aceita anexo de aluno e assistido).
        <AbaDocumentos casoId={casoId} podeAnexar={!eProfessor && !eGestao && aberto} />
      )}
    </>
  )
}