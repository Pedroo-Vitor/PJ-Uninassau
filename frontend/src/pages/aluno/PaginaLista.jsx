import VoltarLink from '../../components/VoltarLink'
import { usePortal } from '../../auth/usePortal'

// Moldura das telas globais (Minhas atividades, Orientações, Eventos).
export default function PaginaLista({ children }) {
  const { base } = usePortal()
  return (
    <>
      <VoltarLink para={base}>Voltar para a tela inicial</VoltarLink>
      {children}
    </>
  )
}