import { useState } from 'react'
import { Link as RouterLink } from 'react-router-dom'
import { Alert, Box, Button, CircularProgress, Link, Typography } from '@mui/material'
import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { listarAtendimentos } from '../../api/casos'
import { cores } from '../../theme'
import { dataBr } from '../../utils/formatar'
import { mensagemDeErro } from '../../utils/erros'
import FiltroChips from '../../components/FiltroChips'
import { usePortal } from '../../auth/usePortal'

const OPCOES = [
  { valor: 'atuais', rotulo: 'Atuais' },
  { valor: 'antigos', rotulo: 'Antigos' },
]

export default function AbaAtendimentos({ casoId, podeRegistrar }) {
  const { base } = usePortal()
  const [periodo, setPeriodo] = useState('atuais')
  const { data, isPending, error } = useQuery({
    queryKey: ['atendimentos', casoId, periodo],
    queryFn: () => listarAtendimentos(casoId, { periodo, por_pagina: 100 }),
    placeholderData: keepPreviousData,
  })

  return (
    <>
      {podeRegistrar && (
        <Button
          component={RouterLink}
          to={`${base}/casos/${casoId}/atendimentos/novo`}
          fullWidth
          variant="contained"
          sx={{ minHeight: 48, borderRadius: '10px', fontSize: 18 /* TAMANHO DA FONTE do botão REGISTRAR ATENDIMENTO */, mb: 2 }}
        >
          Registrar atendimento
        </Button>
      )}
      <Typography component="h2" sx={{ color: cores.azul, fontSize: 24, fontWeight: 700, mb: 1.5 }}>
        Histórico de atendimentos ({data?.total ?? 0})
      </Typography>
      <Box sx={{ width: '70%', mx: 'auto', mb: 2 }}>
        <FiltroChips opcoes={OPCOES} valor={periodo} onChange={setPeriodo} />
      </Box>

      {isPending && <CircularProgress size={24} />}
      {error && <Alert severity="error">{mensagemDeErro(error)}</Alert>}
      {data?.itens.length === 0 && (
        <Typography sx={{ color: cores.cinzaTexto, fontSize: 13 }}>Nenhum atendimento encontrado.</Typography>
      )}

      {data?.itens.map((a) => (
        <Box key={a.id} sx={{ border: `1px solid ${cores.cinzaBorda}`, bgcolor: cores.branco, p: 1.5, mb: 2 }}>
          <Typography sx={{ fontSize: 17 /* TAMANHO DA FONTE do assunto */, fontWeight: 700, color: '#000' }}>
            {a.assunto}
          </Typography>
          <Typography sx={{ fontSize: 12 /* TAMANHO DA FONTE da linha de data */, color: cores.azul, fontWeight: 600, my: 0.5 }}>
            Data: {dataBr(a.data)} às {a.hora_inicio}h - Registro por {a.registrado_por ?? '—'}
          </Typography>
          <Typography
            sx={{
              fontSize: 12, // TAMANHO DA FONTE do resumo
              color: cores.cinzaTexto, // COR do resumo
              display: '-webkit-box',
              WebkitLineClamp: 3, // quantas linhas do resumo aparecem
              WebkitBoxOrient: 'vertical',
              overflow: 'hidden',
            }}
          >
            {a.descricao}
          </Typography>
          <Box sx={{ textAlign: 'right', mt: 1 }}>
            <Link
              component={RouterLink}
              to={`${base}/casos/${casoId}/atendimentos/${a.id}`}
              underline="none"
              sx={{ color: cores.vermelho, fontSize: 12 /* TAMANHO DA FONTE do link */ }}
            >
              Ver detalhes do atendimento →
            </Link>
          </Box>
        </Box>
      ))}
    </>
  )
}