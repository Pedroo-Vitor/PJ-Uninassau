import { cores } from '../theme'

// COR de cada situação do caso: borda e texto = cor; fundo = fundo.
export const SITUACOES = {
  em_andamento: { rotulo: 'Em andamento', cor: cores.verde, fundo: cores.verdeClaro },
  pendente: { rotulo: 'Pendente', cor: cores.laranja, fundo: cores.laranjaClaro },
  encerrado: { rotulo: 'Encerrado', cor: cores.vermelho, fundo: cores.vermelhoClaro },
}

export const MODALIDADES = [
  { valor: 'presencial', rotulo: 'Presencial' },
  { valor: 'online', rotulo: 'Online' },
]
export const ROTULO_MODALIDADE = Object.fromEntries(MODALIDADES.map((m) => [m.valor, m.rotulo]))