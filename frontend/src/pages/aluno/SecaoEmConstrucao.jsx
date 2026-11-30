import VoltarLink from '../../components/VoltarLink'
import AvisoEmConstrucao from '../../components/AvisoEmConstrucao'

export default function SecaoEmConstrucao({ titulo }) {
  return (
    <>
      <VoltarLink para="/aluno">Voltar para a tela inicial</VoltarLink>
      <AvisoEmConstrucao titulo={titulo} />
    </>
  )
}