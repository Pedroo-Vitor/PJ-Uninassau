import { useState } from 'react'
import { Alert, CircularProgress, Typography } from '@mui/material'
import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { listarCasos } from '../../api/casos'
import { cores } from '../../theme'
import { mensagemDeErro } from '../../utils/erros'
import VoltarLink from '../../components/VoltarLink'
import TituloSecao from '../../components/TituloSecao'
import FiltroChips from '../../components/FiltroChips'
import CartaoCaso from '../../components/CartaoCaso'
import { usePortal } from '../../auth/usePortal'

export default function MeusCasos() {
  const { base, eAssistido, eProfessor } = usePortal()
  const [situacao, setSituacao] = useState(undefined) // undefined = todos
  const { data, isPending, error } = useQuery({
    queryKey: ['casos', { situacao }],
    queryFn: () => listarCasos({ situacao, por_pagina: 100 }),
    placeholderData: keepPreviousData,
  })
  const c = data?.contagens ?? {}
  const opcoes = [
    { valor: undefined, rotulo: `Todos (${c.todos ?? 0})` },
    { valor: 'em_andamento', rotulo: `Em andamento (${c.em_andamento ?? 0})` },
    { valor: 'pendente', rotulo: `Pendentes (${c.pendente ?? 0})` },
    { valor: 'encerrado', rotulo: `Encerrados (${c.encerrado ?? 0})` },
  ]

  return (
    <>
      <VoltarLink para={base}>Voltar para a tela inicial</VoltarLink>
    <TituloSecao sx={{ mb: 0 }}>{eProfessor ? 'Casos supervisionados' : 'Meus casos'}</TituloSecao>
    <Typography sx={{ color: cores.cinzaTexto, fontSize: 14, mb: 1.5 }}>
      {eAssistido
        ? 'Casos vinculados ao seu CPF.'
        : eProfessor
          ? 'Casos sob a sua orientação.'
          : 'Casos vinculados à sua matrícula.'}
    </Typography>
      <FiltroChips opcoes={opcoes} valor={situacao} onChange={setSituacao} />
      <div style={{ height: 16 }} />
      {isPending && <CircularProgress size={24} />}
      {error && <Alert severity="error">{mensagemDeErro(error)}</Alert>}
      {data?.itens.length === 0 && (
        <Typography sx={{ color: cores.cinzaTexto, fontSize: 13 }}>Nenhum caso encontrado.</Typography>
      )}
      {data?.itens.map((caso) => <CartaoCaso key={caso.id} caso={caso} mostrarAutor={eProfessor} />)}
    </>
  )
}