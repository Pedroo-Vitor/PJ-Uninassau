// Corta o texto em N linhas com "…" (usado nos resumos dos cartões).
export const limitarLinhas = (linhas) => ({
  display: '-webkit-box',
  WebkitLineClamp: linhas,
  WebkitBoxOrient: 'vertical',
  overflow: 'hidden',
})