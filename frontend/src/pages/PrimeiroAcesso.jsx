import { useState } from 'react'
import { Alert, Box, Button } from '@mui/material'
import LayoutAuth from '../components/LayoutAuth'
import CampoTexto from '../components/CampoTexto'
import { AjudaNPJ, CaixaInfo, TituloTela, VoltarParaLogin } from '../components/AuthPartes'

// Mínimo de 8 caracteres, com letras e números.
const REGRA_SENHA = /^(?=.*[A-Za-z])(?=.*\d).{8,}$/

export default function PrimeiroAcesso() {
  const [identificador, setIdentificador] = useState('')
  const [senha, setSenha] = useState('')
  const [confirmacao, setConfirmacao] = useState('')
  const [erro, setErro] = useState('')
  const [ativada, setAtivada] = useState(false)

  function enviar(evento) {
    evento.preventDefault()
    setErro('')
    setAtivada(false)
    if (!identificador.trim()) {
      setErro('Informe a matrícula ou CPF.')
      return
    }
    if (!REGRA_SENHA.test(senha)) {
      setErro('A senha deve ter no mínimo 8 caracteres, incluindo letras e números.')
      return
    }
    if (senha !== confirmacao) {
      setErro('As senhas não conferem.')
      return
    }
    setAtivada(true) // MVP: confirmação simulada, nada é gravado
  }

  return (
    <LayoutAuth>
      <VoltarParaLogin />
      <Box component="form" noValidate onSubmit={enviar}>
        <TituloTela
          titulo="Primeiro acesso? Ative sua conta"
          subtitulo="Informe a matrícula ou CPF e crie sua senha de acesso"
        />

        {erro && <Alert severity="error" sx={{ mb: 2 }}>{erro}</Alert>}
        {ativada && (
          <Alert severity="success" sx={{ mb: 2 }}>
            Conta ativada. Você já pode voltar ao login. (Simulação do MVP: nada foi gravado.)
          </Alert>
        )}

        <CampoTexto
          rotulo="Matrícula ou CPF"
          placeholder="Digite sua matrícula ou CPF"
          autoComplete="username"
          value={identificador}
          onChange={(e) => setIdentificador(e.target.value)}
        />
        <CaixaInfo
          itens={[
            'Para ativar sua conta, seu CPF ou matrícula deve estar previamente cadastrado e vinculado à Prática Jurídica da UNINASSAU.',
          ]}
        />
        <CampoTexto
          rotulo="Nova senha"
          type="password"
          placeholder="********"
          autoComplete="new-password"
          value={senha}
          onChange={(e) => setSenha(e.target.value)}
        />
        <CampoTexto
          rotulo="Confirme sua senha"
          type="password"
          placeholder="********"
          autoComplete="new-password"
          value={confirmacao}
          onChange={(e) => setConfirmacao(e.target.value)}
        />
        <CaixaInfo itens={['A senha deve conter no mínimo 8 caracteres, incluindo letras e números.']} />

        <Button type="submit" variant="contained" fullWidth>
          ATIVAR CONTA
        </Button>
      </Box>
      <AjudaNPJ />
    </LayoutAuth>
  )
}