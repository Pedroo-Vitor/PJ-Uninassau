import { useState } from 'react'
import { Alert, Button, CircularProgress, Typography } from '@mui/material'
import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { listarAtividades } from '../../api/acompanhamento'
import { cores } from '../../theme'
import { mensagemDeErro } from '../../utils/erros'
import TituloSecao from '../../components/TituloSecao'
import FiltroChips from '../../components/FiltroChips'
import CartaoAtividade from '../../components/CartaoAtividade'
import { Link as RouterLink } from 'react-router-dom' 
import { usePortal } from '../../auth/usePortal'

// podeCriar: botão "Criar atividade +" (professor, caso não encerrado).
export default function AbaAtividades({ casoId, titulo, fixa, limite, podeCriar = false }) {
  const { base, eProfessor } = usePortal()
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

  if (eProfessor) {
    opcoes.push({ valor: 'para_corrigir', rotulo: `Para corrigir (${c.para_corrigir ?? 0})` })
  }

  return (
    <>
        {podeCriar && (
      <Button
        component={RouterLink}
        to={`${base}/casos/${casoId}/atividades/nova`}
        fullWidth
        variant="contained"
        sx={{ minHeight: 48, borderRadius: '10px', fontSize: 18 /* TAMANHO DA FONTE do botão CRIAR ATIVIDADE */, mb: 2 }}
      >
        Criar atividade +
      </Button>
    )}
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