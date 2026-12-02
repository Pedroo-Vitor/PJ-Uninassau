import { useState } from 'react'
import { Alert, CircularProgress, Typography } from '@mui/material'
import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { listarAtividades } from '../../api/acompanhamento'
import { cores } from '../../theme'
import { mensagemDeErro } from '../../utils/erros'
import TituloSecao from '../../components/TituloSecao'
import FiltroChips from '../../components/FiltroChips'
import CartaoAtividade from '../../components/CartaoAtividade'

export default function AbaAtividades({ casoId, titulo, fixa, limite }) {
  const [escolhido, setEscolhido] = useState(undefined) // undefined = todas
  const filtro = fixa ?? escolhido
  const { data, isPending, error } = useQuery({
    queryKey: ['atividades', { casoId: casoId ?? null, filtro: filtro ?? null, limite: limite ?? null }],
    queryFn: () => listarAtividades(casoId, { filtro, por_pagina: limite ?? 100 }),
    placeholderData: keepPreviousData,
  })
  const c = data?.contagens ?? {}
  const opcoes = [
    { valor: undefined, rotulo: `Todas (${c.todos ?? 0})` },
    { valor: 'no_prazo', rotulo: `No prazo (${c.no_prazo ?? 0})` },
    { valor: 'entregue', rotulo: `Entregue (${c.entregue ?? 0})` },
    { valor: 'fora_do_prazo', rotulo: `Fora do prazo (${c.fora_do_prazo ?? 0})` },
  ]

  return (
    <>
      {titulo && <TituloSecao>{titulo}</TituloSecao>}
      {fixa === undefined && (
        <>
          <FiltroChips opcoes={opcoes} valor={escolhido} onChange={setEscolhido} />
          <div style={{ height: 16 }} />
        </>
      )}
      {isPending && <CircularProgress size={24} />}
      {error && <Alert severity="error">{mensagemDeErro(error)}</Alert>}
      {data?.itens.length === 0 && (
        <Typography sx={{ color: cores.cinzaTexto, fontSize: 13 }}>Nenhuma atividade encontrada.</Typography>
      )}
      {data?.itens.map((a) => <CartaoAtividade key={a.id} atividade={a} />)}
    </>
  )
}