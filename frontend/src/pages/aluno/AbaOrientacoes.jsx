import { useState } from 'react'
import { Alert, Box, CircularProgress, Typography } from '@mui/material'
import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { listarOrientacoes } from '../../api/acompanhamento'
import { cores } from '../../theme'
import { mensagemDeErro } from '../../utils/erros'
import TituloSecao from '../../components/TituloSecao'
import FiltroChips from '../../components/FiltroChips'
import CartaoOrientacao from '../../components/CartaoOrientacao'

const OPCOES = [
  { valor: 'atuais', rotulo: 'Atuais' },
  { valor: 'antigos', rotulo: 'Antigos' },
]

// comTotal: mostra "(n)" ao lado do título, como na aba do caso.
export default function AbaOrientacoes({ casoId, titulo, comTotal = false, fixa, limite }) {
  const [escolhido, setEscolhido] = useState('atuais')
  const periodo = fixa ?? escolhido
  const { data, isPending, error } = useQuery({
    queryKey: ['orientacoes', { casoId: casoId ?? null, periodo, limite: limite ?? null }],
    queryFn: () => listarOrientacoes(casoId, { periodo, por_pagina: limite ?? 100 }),
    placeholderData: keepPreviousData,
  })

  return (
    <>
      {titulo && <TituloSecao>{titulo}{comTotal ? ` (${data?.total ?? 0})` : ''}</TituloSecao>}
      {fixa === undefined && (
        <Box sx={{ width: '70%', mx: 'auto', mb: 2 }}>
          <FiltroChips opcoes={OPCOES} valor={escolhido} onChange={setEscolhido} />
        </Box>
      )}
      {isPending && <CircularProgress size={24} />}
      {error && <Alert severity="error">{mensagemDeErro(error)}</Alert>}
      {data?.itens.length === 0 && (
        <Typography sx={{ color: cores.cinzaTexto, fontSize: 13 }}>Nenhuma orientação encontrada.</Typography>
      )}
      {data?.itens.map((o) => <CartaoOrientacao key={o.id} orientacao={o} />)}
    </>
  )
}