import { Link as RouterLink } from 'react-router-dom'
import { Box, Link, Typography } from '@mui/material'
import { cores } from '../theme'
import { dataBr } from '../utils/formatar'
import { limitarLinhas } from '../utils/estilos'
import { estadoDaAtividade } from '../utils/situacao'
import { HORA_LIMITE_ENTREGA } from '../config/npj'
import ChipAtividade from './ChipAtividade'
import { usePortal } from '../auth/usePortal'

export default function CartaoAtividade({ atividade: a }) {
  const { base, eProfessor } = usePortal()
  // O professor quer saber de qual aluno é a atividade; o aluno, de qual professor.
  const pessoa = eProfessor ? `Aluno(a): ${a.aluno?.nome ?? '—'}` : (a.professor?.nome ?? '—')
  return (
    <Box sx={{ border: `1px solid ${cores.cinzaBorda}`, bgcolor: cores.branco, p: 1.5, mb: 2 }}>
      <ChipAtividade chave={estadoDaAtividade(a)} />
      <Typography sx={{ fontSize: 17 /* TAMANHO DA FONTE do título */, fontWeight: 700, color: '#000', mt: 1.5, mb: 0.75 }}>
        {a.titulo}
      </Typography>
      <Typography sx={{ fontSize: 14 /* TAMANHO DA FONTE do resumo */, color: '#000', mb: 1, ...limitarLinhas(3) }}>
        {a.descricao}
      </Typography>
      {a.observacao && (
        <Typography
          sx={{ fontSize: 11, color: cores.vermelho, fontStyle: 'italic', mb: 1, ...limitarLinhas(1) }}
        >
          OBS: {a.observacao}
        </Typography>
      )}
      <Typography sx={{ fontSize: 11, color: cores.cinzaTexto }}>
        {dataBr(a.prazo)} até às {HORA_LIMITE_ENTREGA} • {pessoa}
      </Typography>
      <Typography sx={{ fontSize: 11, color: cores.cinzaTexto }}>
        Caso: {a.caso.titulo} - {a.caso.assistido?.nome}
      </Typography>
      <Box sx={{ textAlign: 'right', mt: 1 }}>
        <Link
          component={RouterLink}
          to={`${base}/casos/${a.caso_id}/atividades/${a.id}`}
          underline="none"
          sx={{ color: cores.vermelho, fontSize: 12 }}
        >
          Ver detalhes da atividade →
        </Link>
      </Box>
    </Box>
  )
}