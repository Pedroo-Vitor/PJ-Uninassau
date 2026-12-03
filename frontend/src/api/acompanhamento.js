import api from './client'

// Sem casoId: lista de todos os casos visíveis. Com casoId: só daquele caso.
const rota = (casoId, recurso) => (casoId ? `/casos/${casoId}/${recurso}` : `/${recurso}`)

export const listarAtividades = (casoId, params) =>
  api.get(rota(casoId, 'atividades'), { params }).then((r) => r.data)
export const obterAtividade = (casoId, id) =>
  api.get(`/casos/${casoId}/atividades/${id}`).then((r) => r.data.atividade)
export const entregarAtividade = (casoId, id, dados) =>
  api.post(`/casos/${casoId}/atividades/${id}/entregar`, dados).then((r) => r.data.atividade)
export const desfazerEntrega = (casoId, id) =>
  api.post(`/casos/${casoId}/atividades/${id}/desfazer-entrega`).then((r) => r.data.atividade)

export const listarOrientacoes = (casoId, params) =>
  api.get(rota(casoId, 'orientacoes'), { params }).then((r) => r.data)
export const obterOrientacao = (casoId, id) =>
  api.get(`/casos/${casoId}/orientacoes/${id}`).then((r) => r.data.orientacao)

export const listarPrazos = (casoId, params) =>
  api.get(rota(casoId, 'prazos'), { params }).then((r) => r.data)

// Professor
export const criarAtividade = (casoId, dados) =>
  api.post(`/casos/${casoId}/atividades`, dados).then((r) => r.data.atividade)
export const validarAtividade = (casoId, id, dados) =>
  api.post(`/casos/${casoId}/atividades/${id}/validar`, dados).then((r) => r.data.atividade)
export const registrarOrientacao = (casoId, dados) =>
  api.post(`/casos/${casoId}/orientacoes`, dados).then((r) => r.data.orientacao)