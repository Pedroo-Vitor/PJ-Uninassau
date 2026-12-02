import { Link as RouterLink, Navigate, useParams } from 'react-router-dom'
import { Alert, Box, CircularProgress } from '@mui/material'
import { useQuery } from '@tanstack/react-query'
import { obterCaso } from '../../api/casos'
import { cores } from '../../theme'
import { mensagemDeErro } from '../../utils/erros'
import VoltarLink from '../../components/VoltarLink'
import AvisoEmConstrucao from '../../components/AvisoEmConstrucao'
import VisaoGeral from './VisaoGeral'
import AbaAtendimentos from './AbaAtendimentos'
import AbaAtividades from './AbaAtividades'
import AbaOrientacoes from './AbaOrientacoes'
import AbaEventos from './AbaEventos'

const ABAS = [
  { id: 'visao-geral', rotulo: 'Visão Geral' },
  { id: 'eventos', rotulo: 'Eventos' },
  { id: 'atendimentos', rotulo: 'Atendimentos' },
  { id: 'documentos', rotulo: 'Documentos' },
  { id: 'atividades', rotulo: 'Atividades' },
  { id: 'orientacoes', rotulo: 'Orientações' },
]

export default function DetalheCaso() {
  const { casoId, aba = 'visao-geral' } = useParams()
  const { data: caso, isPending, error } = useQuery({
    queryKey: ['caso', casoId],
    queryFn: () => obterCaso(casoId),
  })

  if (!ABAS.some((a) => a.id === aba)) {
    return <Navigate to={`/aluno/casos/${casoId}`} replace />
  }

  return (
    <>
      <VoltarLink para="/aluno/casos">Voltar para meus casos</VoltarLink>

      <Box sx={{ display: 'flex', gap: 0.75, overflowX: 'auto', mb: 3 }}>
        {ABAS.map((a) => {
          const ativa = a.id === aba
          return (
            <Box
              key={a.id}
              component={RouterLink}
              to={`/aluno/casos/${casoId}/${a.id}`}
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
      {caso && aba === 'atendimentos' && (
        <AbaAtendimentos casoId={casoId} podeRegistrar={caso.situacao !== 'encerrado'} />
      )}
      {caso && aba === 'eventos' && (
        <AbaEventos casoId={casoId} titulo="Próximos eventos" corTitulo={cores.vermelho} fixa="proximos" />
      )}
      {caso && aba === 'atividades' && <AbaAtividades casoId={casoId} titulo="Atividades" />}
      {caso && aba === 'orientacoes' && (
        <AbaOrientacoes casoId={casoId} titulo="Orientações do professor(a)" comTotal />
      )}
      {caso && aba === 'documentos' && <AvisoEmConstrucao titulo="Documentos" />}
    </>
  )
}