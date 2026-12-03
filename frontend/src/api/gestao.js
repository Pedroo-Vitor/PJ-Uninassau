import api from './client'

// Tira '', null e undefined: o backend só recebe os filtros/campos preenchidos.
export function semVazios(objeto) {
  return Object.fromEntries(Object.entries(objeto).filter(([, v]) => v !== '' && v != null))
}

// Painel
export const obterDashboard = (params) => api.get('/dashboard', { params }).then((r) => r.data)

// Cadastros
export const listarAssistidos = (params) => api.get('/assistidos', { params }).then((r) => r.data)
export const obterAssistido = (id) => api.get(`/assistidos/${id}`).then((r) => r.data.assistido)
export const criarAssistido = (dados) => api.post('/assistidos', dados).then((r) => r.data)
export const listarUsuarios = (params) => api.get('/usuarios', { params }).then((r) => r.data)
export const criarUsuario = (dados) => api.post('/usuarios', dados).then((r) => r.data)
export const atualizarUsuario = (id, dados) => api.patch(`/usuarios/${id}`, dados).then((r) => r.data.usuario)

// Atendimento inicial, histórico e abertura do caso
export const listarAtendimentosGestao = (params) => api.get('/atendimentos', { params }).then((r) => r.data)
export const registrarAtendimentoInicial = (dados) =>
  api.post('/atendimentos', dados).then((r) => r.data.atendimento)
export const abrirCaso = (dados) => api.post('/casos', dados).then((r) => r.data.caso)

// Vínculos
export const vincularAluno = (casoId, alunoId) =>
  api.post(`/casos/${casoId}/alunos`, { aluno_id: alunoId }).then((r) => r.data.caso)
export const desvincularAluno = (casoId, alunoId) =>
  api.delete(`/casos/${casoId}/alunos/${alunoId}`).then((r) => r.data.caso)
export const definirProfessor = (casoId, professorId) =>
  api.put(`/casos/${casoId}/professor`, { professor_id: professorId }).then((r) => r.data.caso)