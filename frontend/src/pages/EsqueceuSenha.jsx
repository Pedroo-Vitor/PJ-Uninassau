import { useState } from 'react'
import { Alert, Box, Button } from '@mui/material'
import LayoutAuth from '../components/LayoutAuth'
import CampoTexto from '../components/CampoTexto'
import { AjudaNPJ, CaixaInfo, TituloTela, VoltarParaLogin } from '../components/AuthPartes'

// Texto do botão. O Figma diz "ATIVAR CONTA", mas esta tela é de redefinição.
const TEXTO_BOTAO = 'ENVIAR LINK'

export default function EsqueceuSenha() {
  const [identificador, setIdentificador] = useState('')
  const [email, setEmail] = useState('')
  const [erro, setErro] = useState('')
  const [enviado, setEnviado] = useState(false)

  function enviar(evento) {
    evento.preventDefault()
    setErro('')
    setEnviado(false)
    if (!identificador.trim() || !email.trim()) {
      setErro('Preencha a matrícula ou CPF e o e-mail.')
      return
    }
    if (!/^\S+@\S+\.\S+$/.test(email.trim())) {
      setErro('Informe um e-mail válido.')
      return
    }
    setEnviado(true) // MVP: confirmação simulada, nenhum e-mail é enviado
  }

  return (
    <LayoutAuth>
      <VoltarParaLogin />
      <Box component="form" noValidate onSubmit={enviar}>
        <TituloTela
          titulo="Esqueceu a senha?"
          subtitulo="Informe a matrícula ou CPF e o e-mail cadastrado para receber o link de redefinição"
        />

        {erro && <Alert severity="error" sx={{ mb: 2 }}>{erro}</Alert>}
        {enviado && (
          <Alert severity="success" sx={{ mb: 2 }}>
            Se os dados corresponderem ao cadastro, o link de redefinição será enviado ao
            e-mail informado. (Simulação do MVP: nenhum e-mail é enviado.)
          </Alert>
        )}

        <CampoTexto
          rotulo="Matrícula ou CPF"
          placeholder="Digite sua matrícula ou CPF"
          autoComplete="username"
          value={identificador}
          onChange={(e) => setIdentificador(e.target.value)}
        />
        <CampoTexto
          rotulo="E-mail"
          type="email"
          placeholder="seu.email@.com"
          autoComplete="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
        <CaixaInfo
          itens={[
            'As instruções serão enviadas para o e-mail informado se ele corresponder ao seu cadastro.',
            'Caso não tenha mais acesso ao e-mail, procure a secretaria da Prática Jurídica.',
          ]}
        />

        <Button type="submit" variant="contained" fullWidth>
          {TEXTO_BOTAO}
        </Button>
      </Box>
      <AjudaNPJ />
    </LayoutAuth>
  )
}