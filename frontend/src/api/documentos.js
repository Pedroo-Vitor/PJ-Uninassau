import api from './client'

export const listarDocumentos = (casoId) =>
  api.get(`/casos/${casoId}/documentos`).then((r) => r.data)

export const anexarDocumento = (casoId, arquivo) => {
  const form = new FormData()
  form.append('arquivo', arquivo)
  return api.post(`/casos/${casoId}/documentos`, form).then((r) => r.data.documento)
}

export const removerDocumento = (casoId, id) =>
  api.delete(`/casos/${casoId}/documentos/${id}`).then((r) => r.data)

// O download exige o token no cabeçalho, então não dá para usar um link simples:
// baixa como blob e dispara o salvamento no navegador.
export async function baixarDocumento(casoId, documento) {
  const { data } = await api.get(`/casos/${casoId}/documentos/${documento.id}/download`, {
    responseType: 'blob',
  })
  const url = URL.createObjectURL(data)
  const link = document.createElement('a')
  link.href = url
  link.download = documento.nome
  document.body.appendChild(link)
  link.click()
  link.remove()
  URL.revokeObjectURL(url)
}