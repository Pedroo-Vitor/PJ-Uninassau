import { useState } from 'react'
import { Alert, Box, CircularProgress, Typography } from '@mui/material'
import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { listarPrazos } from '../../api/acompanhamento'
import { cores } from '../../theme'
import { mensagemDeErro } from '../../utils/erros'
import TituloSecao from '../../components/TituloSecao'
import FiltroChips from '../../components/FiltroChips'
import CartaoEvento from '../../components/CartaoEvento'

const OPCOES = [
  { valor: 'proximos', rotulo: 'Próximos' },
  { valor: 'concluidos', rotulo: 'Concluídos' },
]

export default function AbaEventos({ casoId, titulo, corTitulo, fixa, limite }) {
  const [escolhido, setEscolhido] = useState('proximos')
  const situacao = fixa ?? escolhido
  const { data, isPending, error } = useQuery({
    queryKey: ['prazos', { casoId: casoId ?? null, situacao, limite: limite ?? null }],
    queryFn: () => listarPrazos(casoId, { situacao, por_pagina: limite ?? 100 }),
    placeholderData: keepPreviousData,
  })

  return (
    <>
      {titulo && <TituloSecao cor={corTitulo}>{titulo}</TituloSecao>}
      {fixa === undefined && (
        <Box sx={{ width: '70%', mx: 'auto', mb: 2 }}>
          <FiltroChips opcoes={OPCOES} valor={escolhido} onChange={setEscolhido} />
        </Box>
      )}
      {isPending && <CircularProgress size={24} />}
      {error && <Alert severity="error">{mensagemDeErro(error)}</Alert>}
      {data?.itens.length === 0 && (
        <Typography sx={{ color: cores.cinzaTexto, fontSize: 13 }}>Nenhum evento encontrado.</Typography>
      )}
      {data?.itens.map((e) => <CartaoEvento key={e.id} evento={e} />)}
    </>
  )
}