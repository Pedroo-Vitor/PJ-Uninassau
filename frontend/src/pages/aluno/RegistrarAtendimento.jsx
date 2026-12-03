import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { Alert, Box, Button, CircularProgress, MenuItem, TextField, Typography } from '@mui/material'
import FolderOpenOutlined from '@mui/icons-material/FolderOpenOutlined'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { obterCaso, registrarAtendimento } from '../../api/casos'
import { useAuth } from '../../auth/useAuth'
import { cores } from '../../theme'
import { hojeLocal } from '../../utils/formatar'
import { errosDeCampo, mensagemDeErro } from '../../utils/erros'
import { MODALIDADES } from '../../utils/situacao'
import VoltarLink from '../../components/VoltarLink'
import CartaoInfo from '../../components/CartaoInfo'
import { usePortal } from '../../auth/usePortal'

// Rótulo + campo, como no design.
function Campo({ rotulo, erro, children }) {
  return (
    <Box sx={{ mb: 2.5 }}>
      <Typography
        sx={{ fontSize: 16 /* TAMANHO DA FONTE dos rótulos do formulário */, fontWeight: 700, color: '#000', mb: 0.75 }}
      >
        {rotulo}
      </Typography>
      {children}
      {erro && <Typography sx={{ color: cores.vermelho, fontSize: 12, mt: 0.5 }}>{erro}</Typography>}
    </Box>
  )
}

export default function RegistrarAtendimento() {
  const { casoId } = useParams()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const { user } = useAuth()
  const { base } = usePortal()
  const voltar = `${base}/casos/${casoId}/atendimentos`

  const { data: caso, isPending } = useQuery({ queryKey: ['caso', casoId], queryFn: () => obterCaso(casoId) })
  const [form, setForm] = useState(() => ({
    assunto: '',
    descricao: '',
    participantes: '',
    data: hojeLocal(),
    hora_inicio: '',
    hora_termino: '',
    modalidade: 'presencial',
    local: '',
  }))
  const campo = (nome) => ({
    value: form[nome],
    onChange: (e) => setForm((f) => ({ ...f, [nome]: e.target.value })),
  })

  const salvar = useMutation({
    mutationFn: () => registrarAtendimento(casoId, form),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['atendimentos', casoId] })
      navigate(voltar)
    },
  })
  const erros = errosDeCampo(salvar.error)
  const semDetalhes = salvar.isError && Object.keys(erros).length === 0

  return (
    <>
      <VoltarLink para={voltar}>Voltar</VoltarLink>
      {isPending && <CircularProgress size={24} />}
      {caso && (
        <Box
          component="form"
          onSubmit={(e) => {
            e.preventDefault()
            salvar.mutate()
          }}
          noValidate
        >
          <Campo rotulo="Assunto do atendimento" erro={erros.assunto}>
            <TextField {...campo('assunto')} error={!!erros.assunto} placeholder="Ex: Orientações sobre direito do consumidor..." />
          </Campo>
          <Campo rotulo="Descrição do atendimento" erro={erros.descricao}>
            <TextField {...campo('descricao')} error={!!erros.descricao} multiline minRows={4} placeholder="Descreva a demanda apresentada e as informações relevantes..." />
          </Campo>
          <Campo rotulo="Participantes do atendimento" erro={erros.participantes}>
            <TextField {...campo('participantes')} error={!!erros.participantes} multiline minRows={2} placeholder="Informe quem participou do atendimento, incluindo acompanhantes, se houver..." />
          </Campo>
          <Campo rotulo="Data do atendimento" erro={erros.data}>
            <TextField {...campo('data')} type="date" error={!!erros.data} />
          </Campo>
          <Campo rotulo="Horário" erro={erros.hora_inicio ?? erros.hora_termino}>
            <Box sx={{ display: 'grid', gap: 1.5 }}>
              <TextField {...campo('hora_inicio')} type="time" label="Início" error={!!erros.hora_inicio} slotProps={{ inputLabel: { shrink: true } }} />
              <TextField {...campo('hora_termino')} type="time" label="Término" error={!!erros.hora_termino} slotProps={{ inputLabel: { shrink: true } }} />
            </Box>
          </Campo>
          <Campo rotulo="Modalidade" erro={erros.modalidade}>
            <TextField {...campo('modalidade')} select error={!!erros.modalidade}>
              {MODALIDADES.map((m) => (
                <MenuItem key={m.valor} value={m.valor}>{m.rotulo}</MenuItem>
              ))}
            </TextField>
          </Campo>
          <Campo rotulo="Local do atendimento" erro={erros.local}>
            <TextField {...campo('local')} error={!!erros.local} placeholder="UNINASSAU - sala 401, Google Meet..." />
          </Campo>

          <CartaoInfo icone={PersonOutlined} rotulo="Registrado por" sx={{ mb: 2 }}>{user.nome}</CartaoInfo>
          <CartaoInfo icone={FolderOpenOutlined} rotulo="Caso" sx={{ mb: 3 }}>
            {caso.titulo} - {caso.assistido?.nome}
          </CartaoInfo>

          {semDetalhes && <Alert severity="error" sx={{ mb: 2 }}>{mensagemDeErro(salvar.error)}</Alert>}

          <Box sx={{ display: 'flex', gap: 2 }}>
            <Button
              fullWidth
              variant="contained"
              color="secondary" // COR do botão CANCELAR (vermelho do tema)
              onClick={() => navigate(voltar)}
              sx={{ minHeight: 52, fontSize: 18 /* TAMANHO DA FONTE dos botões do formulário */ }}
            >
              Cancelar
            </Button>
            <Button
              fullWidth
              type="submit"
              variant="contained"
              disabled={salvar.isPending}
              sx={{ minHeight: 52, fontSize: 18 }}
            >
              {salvar.isPending ? 'Registrando...' : 'Registrar'}
            </Button>
          </Box>
        </Box>
      )}
    </>
  )
}