import { Link as RouterLink } from 'react-router-dom'
import { Alert, Box, CircularProgress, Link, Typography } from '@mui/material'
import { useQuery } from '@tanstack/react-query'
import { listarAlunosVinculados } from '../../api/casos'
import { cores } from '../../theme'
import { mensagemDeErro } from '../../utils/erros'
import { SITUACOES } from '../../utils/situacao'
import TituloSecao from '../../components/TituloSecao'

// Alunos dos casos que o professor supervisiona (RF-08).
export default function AlunosVinculados() {
  const { data, isPending, error } = useQuery({ queryKey: ['alunos-vinculados'], queryFn: listarAlunosVinculados })

  return (
    <>
      <TituloSecao>Alunos vinculados ({data?.total ?? 0})</TituloSecao>
      {isPending && <CircularProgress size={24} />}
      {error && <Alert severity="error">{mensagemDeErro(error)}</Alert>}
      {data?.itens.length === 0 && (
        <Typography sx={{ color: cores.cinzaTexto, fontSize: 13 }}>Nenhum aluno vinculado aos seus casos.</Typography>
      )}
      {data?.itens.map((aluno) => (
        <Box key={aluno.id} sx={{ border: `1px solid ${cores.cinzaBorda}`, bgcolor: cores.branco, p: 1.5, mb: 2 }}>
          <Typography sx={{ fontSize: 17, fontWeight: 700, color: '#000' }}>{aluno.nome}</Typography>
          <Typography sx={{ fontSize: 12, color: cores.cinzaTexto, mb: 1 }}>
            Matrícula: {aluno.matricula}
            {aluno.periodo ? ` • ${aluno.periodo}º período` : ''}
            {aluno.telefone ? ` • ${aluno.telefone}` : ''}
          </Typography>
          {aluno.casos.map((caso) => (
            <Box key={caso.id} sx={{ display: 'flex', justifyContent: 'space-between', gap: 1, fontSize: 13 }}>
              <Link
                component={RouterLink}
                to={`/professor/casos/${caso.id}`}
                underline="none"
                sx={{ color: cores.vermelho, fontSize: 13 }}
              >
                {caso.titulo} →
              </Link>
              <Typography sx={{ fontSize: 11, color: SITUACOES[caso.situacao]?.cor, fontWeight: 700 }}>
                {SITUACOES[caso.situacao]?.rotulo}
              </Typography>
            </Box>
          ))}
        </Box>
      ))}
    </>
  )
}