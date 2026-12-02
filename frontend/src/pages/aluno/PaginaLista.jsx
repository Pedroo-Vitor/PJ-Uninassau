import VoltarLink from '../../components/VoltarLink'

// Moldura das telas globais (Minhas atividades, Orientações, Eventos).
export default function PaginaLista({ children }) {
  return (
    <>
      <VoltarLink para="/aluno">Voltar para a tela inicial</VoltarLink>
      {children}
    </>
  )
}