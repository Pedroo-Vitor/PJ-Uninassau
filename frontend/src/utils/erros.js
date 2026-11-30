export function mensagemDeErro(erro, padrao = 'Não foi possível concluir. Tente novamente.') {
  return erro?.response?.data?.erro ?? padrao
}

// Erros de validação do backend ({detalhes: {campo: ['msg']}}) -> {campo: 'msg'}
export function errosDeCampo(erro) {
  const detalhes = erro?.response?.data?.detalhes
  if (!detalhes || typeof detalhes !== 'object') return {}
  return Object.fromEntries(
    Object.entries(detalhes).map(([campo, msg]) => [
      campo,
      Array.isArray(msg) ? msg.join(' ') : String(msg),
    ]),
  )
}