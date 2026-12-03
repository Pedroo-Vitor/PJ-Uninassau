// 'AAAA-MM-DD' -> 'DD/MM/AAAA' (sem new Date, para não deslocar o dia por fuso).
export function dataBr(iso) {
  if (!iso) return ''
  const [ano, mes, dia] = iso.slice(0, 10).split('-')
  return `${dia}/${mes}/${ano}`
}

// '20260001' -> '20****01'
export function mascararMatricula(matricula) {
  if (!matricula || matricula.length < 5) return matricula ?? ''
  return `${matricula.slice(0, 2)}****${matricula.slice(-2)}`
}

// '123.456.789-00' -> '123.***.***-00' (minimização de dados na tela)
export function mascararCpf(cpf) {
  if (!cpf || cpf.length !== 14) return cpf ?? ''
  return `${cpf.slice(0, 3)}.***.***-${cpf.slice(-2)}`
}

// Primeiro dia do mês atual, 'AAAA-MM-DD'
export function inicioDoMes() {
  return `${hojeLocal().slice(0, 8)}01`
}

// Data de hoje no fuso do navegador, 'AAAA-MM-DD' (valor do <input type="date">).
export function hojeLocal() {
  const d = new Date()
  const dois = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${dois(d.getMonth() + 1)}-${dois(d.getDate())}`
}

// 'AAAA-MM-DDTHH:MM:SS' -> 'HH:MM'
export function horaBr(iso) {
  return iso ? iso.slice(11, 16) : ''
}

// 2516582 -> '2.4 MB' (o design usa ponto decimal)
export function tamanhoBr(bytes) {
  if (bytes == null) return ''
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}