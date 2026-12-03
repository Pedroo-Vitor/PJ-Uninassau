import api from './client'

export const listarCasos = (params) => api.get('/casos', { params }).then((r) => r.data)
export const obterCaso = (id) => api.get(`/casos/${id}`).then((r) => r.data.caso)
export const listarAtendimentos = (casoId, params) =>
  api.get(`/casos/${casoId}/atendimentos`, { params }).then((r) => r.data)
export const obterAtendimento = (casoId, atendimentoId) =>
  api.get(`/casos/${casoId}/atendimentos/${atendimentoId}`).then((r) => r.data.atendimento)
export const registrarAtendimento = (casoId, dados) =>
  api.post(`/casos/${casoId}/atendimentos`, dados).then((r) => r.data.atendimento)

// Professor e gestão
export const alterarSituacao = (casoId, dados) =>
  api.patch(`/casos/${casoId}/situacao`, dados).then((r) => r.data.caso)
export const obterPainel = () => api.get('/painel').then((r) => r.data)
export const listarAlunosVinculados = () => api.get('/alunos/vinculados').then((r) => r.data)