import { createTheme } from '@mui/material/styles'

// PALETA DO APP: para mudar uma cor no app inteiro, altere aqui.
export const cores = {
  azul: '#233367', // texto, botões, cabeçalho e rodapé
  amarelo: '#F1E52F',
  vermelho: '#BF0436', // faixa e links de destaque
  branco: '#FFFFFF',
  cinzaTexto: '#64748B', // textos informativos
  cinzaBorda: '#C5D0DE', // traçado e placeholder dos campos
  fundo: '#F8FAFC', // fundo do app
  // Estimadas a partir das imagens do Figma (não estavam na sua lista):
  azulClaro: '#EEF2FF', // fundo do perfil selecionado
  fundoInfo: '#F1F5F9', // caixinhas de aviso
    // Estimadas a partir das imagens do Figma (situação do caso e da atividade):
  verde: '#1B6B4F', // "Em andamento" e "Entregue"
  verdeClaro: '#E9F8F0',
  laranja: '#E6A445', // "Pendente" e "No prazo"
  laranjaClaro: '#FEF3C7',
  vermelhoClaro: '#FDECEF', // fundo de "Encerrado" e "Fora do prazo"
}

const theme = createTheme({
  palette: {
    primary: { main: cores.azul, contrastText: cores.branco },
    secondary: { main: cores.vermelho },
    background: { default: cores.fundo, paper: cores.branco },
    text: { primary: cores.azul, secondary: cores.cinzaTexto },
    divider: cores.cinzaBorda,
  },
  shape: { borderRadius: 12 },
  typography: {
    fontFamily: '"Inter", system-ui, "Segoe UI", Roboto, sans-serif',
    button: { textTransform: 'uppercase', fontWeight: 700 },
  },
  components: {
    MuiButton: {
      defaultProps: { disableElevation: true },
      styleOverrides: {
        root: {
          minHeight: 44, // alvo de toque confortável no celular
          borderRadius: 10,
          fontSize: 16, // TAMANHO DA FONTE dos botões (ENTRAR, ATIVAR CONTA...)
        },
        // COR do botão preenchido: palette.primary.main (cores.azul) e texto contrastText (branco)
      },
    },
    MuiTextField: { defaultProps: { fullWidth: true } },
    MuiOutlinedInput: {
      styleOverrides: {
        root: {
          backgroundColor: cores.branco,
          borderRadius: 12,
          fontSize: 14, // TAMANHO DA FONTE do texto digitado nos campos
          // COR do traçado do campo (normal, hover e foco):
          '& .MuiOutlinedInput-notchedOutline': { borderColor: cores.cinzaBorda },
          '&:hover .MuiOutlinedInput-notchedOutline': { borderColor: cores.cinzaBorda },
          '&.Mui-focused .MuiOutlinedInput-notchedOutline': {
            borderColor: cores.azul,
            borderWidth: 1,
          },
        },
        input: {
          padding: '17px 14px', // com fonte 14 dá ~54 px de altura, como no Figma
          // COR do placeholder dos campos:
          '&::placeholder': { color: cores.cinzaBorda, opacity: 1 },
        },
      },
    },
  },
})

export default theme