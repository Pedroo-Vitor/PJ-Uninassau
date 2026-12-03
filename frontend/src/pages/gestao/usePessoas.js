import { useQuery } from '@tanstack/react-query'
import { listarUsuarios } from '../../api/gestao'

// Alunos ou professores para filtros e vínculos. O "id" usado nos filtros e
// vínculos é o perfil_id (id da tabela aluno/professor), não o id do usuário.
export function usePessoas(perfil) {
  return useQuery({
    queryKey: ['usuarios', perfil],
    queryFn: () => listarUsuarios({ perfil, por_pagina: 100 }),
    select: (dados) => dados.itens,
  })
}