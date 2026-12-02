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

// Estados da atividade (selo): no prazo / fora do prazo / entregue + os estados do professor.
export const ESTADOS_ATIVIDADE = {
  no_prazo: { rotulo: 'No prazo', cor: cores.laranja, fundo: cores.laranjaClaro },
  fora_do_prazo: { rotulo: 'Fora do prazo', cor: cores.vermelho, fundo: cores.vermelhoClaro },
  entregue: { rotulo: 'Entregue', cor: cores.verde, fundo: cores.verdeClaro },
  validada: { rotulo: 'Validada', cor: cores.verde, fundo: cores.verdeClaro },
  revisao: { rotulo: 'Revisão solicitada', cor: cores.laranja, fundo: cores.laranjaClaro },
}

export function estadoDaAtividade(atividade) {
  if (atividade.status === 'validada' || atividade.status === 'revisao') return atividade.status
  return atividade.situacao_prazo
}

export const ESTADOS_DOCUMENTO = {
  validado: { rotulo: 'Validado', cor: cores.verde, fundo: cores.verdeClaro },
  em_analise: { rotulo: 'Em análise', cor: cores.laranja, fundo: cores.laranjaClaro },
}