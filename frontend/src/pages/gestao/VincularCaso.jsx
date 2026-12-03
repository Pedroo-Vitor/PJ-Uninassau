import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import {
  Alert, Box, Button, CircularProgress, Dialog, DialogActions, DialogContent, DialogTitle,
  Link, TextField, Typography,
} from '@mui/material'
import FolderOpenOutlined from '@mui/icons-material/FolderOpenOutlined'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import PeopleOutlined from '@mui/icons-material/PeopleOutlined'
import RadioButtonChecked from '@mui/icons-material/RadioButtonChecked'
import RadioButtonUnchecked from '@mui/icons-material/RadioButtonUnchecked'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { obterCaso } from '../../api/casos'
import { definirProfessor, desvincularAluno, vincularAluno } from '../../api/gestao'
import { cores } from '../../theme'
import { mascararMatricula } from '../../utils/formatar'
import { mensagemDeErro } from '../../utils/erros'
import VoltarLink from '../../components/VoltarLink'
import CartaoInfo from '../../components/CartaoInfo'
import CampoForm from '../../components/CampoForm'
import BotoesFormulario from '../../components/BotoesFormulario'
import LinhaPessoa from './LinhaPessoa'
import { usePessoas } from './usePessoas'

const Marcador = ({ marcado }) =>
  marcado ? <RadioButtonChecked sx={{ color: cores.azul }} /> : <RadioButtonUnchecked sx={{ color: cores.cinzaBorda }} />

const detalheAluno = (a) => `Matrícula ${mascararMatricula(a?.matricula)}${a?.periodo ? ` • ${a.periodo}º período` : ''}`

// Lista para escolher pessoas (vários alunos ou um professor).
function DialogoEscolha({ aberto, titulo, pessoas, multiplo, rotuloConfirmar, aviso, onFechar, onConfirmar }) {
  const [busca, setBusca] = useState('')
  const [marcados, setMarcados] = useState([])
  const termo = busca.trim().toLowerCase()
  const visiveis = pessoas.filter(
    (p) => !termo || p.nome.toLowerCase().includes(termo) || (p.matricula ?? '').includes(termo),
  )

  function alternar(id) {
    setMarcados((atual) => {
      if (!multiplo) return [id]
      return atual.includes(id) ? atual.filter((x) => x !== id) : [...atual, id]
    })
  }
  function fechar(confirmar) {
    if (confirmar) onConfirmar(marcados)
    else onFechar()
    setMarcados([])
    setBusca('')
  }

  return (
    <Dialog open={aberto} onClose={() => fechar(false)} fullWidth maxWidth="xs">
      <DialogTitle sx={{ color: cores.azul, fontWeight: 700 }}>{titulo}</DialogTitle>
      <DialogContent>
        <TextField
          value={busca}
          onChange={(e) => setBusca(e.target.value)}
          placeholder="Nome ou matrícula..."
          sx={{ mt: 1, mb: 2 }}
        />
        {visiveis.length === 0 && (
          <Typography sx={{ fontSize: 13, color: cores.cinzaTexto, mb: 1 }}>Ninguém disponível.</Typography>
        )}
        {visiveis.map((p) => (
          <LinhaPessoa
            key={p.perfil_id}
            nome={p.nome}
            detalhe={detalheAluno(p)}
            selecionada={marcados.includes(p.perfil_id)}
            onClick={() => alternar(p.perfil_id)}
            acao={<Marcador marcado={marcados.includes(p.perfil_id)} />}
          />
        ))}
        {aviso && <Typography sx={{ fontSize: 12, color: cores.cinzaTexto }}>{aviso}</Typography>}
      </DialogContent>
      <DialogActions sx={{ px: 3, pb: 2, gap: 1 }}>
        <Button fullWidth variant="contained" color="secondary" onClick={() => fechar(false)}>Cancelar</Button>
        <Button fullWidth variant="contained" disabled={marcados.length === 0} onClick={() => fechar(true)}>
          {multiplo ? `${rotuloConfirmar} (${marcados.length})` : rotuloConfirmar}
        </Button>
      </DialogActions>
    </Dialog>
  )
}

function FormVinculos({ caso }) {
  const casoId = String(caso.id)
  const voltar = `/gestao/casos/${casoId}`
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const alunos = usePessoas('aluno')
  const professores = usePessoas('professor')

  const idsOriginais = caso.alunos.map((a) => a.id)
  const professorOriginal = caso.professor?.id ?? null
  const [alunosIds, setAlunosIds] = useState(idsOriginais)
  const [professorId, setProfessorId] = useState(professorOriginal)
  const [dialogo, setDialogo] = useState(null) // 'alunos' | 'professor' | null
  const [aviso, setAviso] = useState('')

  const alunoPorId = Object.fromEntries((alunos.data ?? []).map((u) => [u.perfil_id, u]))
  const professorPorId = Object.fromEntries((professores.data ?? []).map((u) => [u.perfil_id, u]))
  const nomeAluno = (id) => alunoPorId[id]?.nome ?? caso.alunos.find((a) => a.id === id)?.nome ?? '—'
  const professor = professorId
    ? professorPorId[professorId] ?? (caso.professor?.id === professorId ? caso.professor : null)
    : null

  // Adiciona primeiro e remove por último: o backend não deixa o caso sem aluno.
  const salvar = useMutation({
    mutationFn: async () => {
      for (const id of alunosIds.filter((id) => !idsOriginais.includes(id))) await vincularAluno(casoId, id)
      if (professorId !== professorOriginal) await definirProfessor(casoId, professorId)
      for (const id of idsOriginais.filter((id) => !alunosIds.includes(id))) await desvincularAluno(casoId, id)
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['caso', casoId] })
      queryClient.invalidateQueries({ queryKey: ['casos'] })
      queryClient.invalidateQueries({ queryKey: ['dashboard'] })
      navigate(voltar)
    },
    // Parte pode ter sido gravada: recarrega o caso para a tela de detalhe ficar certa.
    onError: () => queryClient.invalidateQueries({ queryKey: ['caso', casoId] }),
  })

  function enviar(e) {
    e.preventDefault()
    if (alunosIds.length === 0) return setAviso('Escolha pelo menos um aluno responsável.')
    if (!professorId) return setAviso('Escolha o professor orientador.')
    setAviso('')
    salvar.mutate()
  }

  return (
    <Box component="form" noValidate onSubmit={enviar}>
      <Box sx={{ border: `1px solid ${cores.cinzaBorda}`, bgcolor: cores.branco, p: 2, mb: 3 }}>
        <Typography component="h2" sx={{ color: cores.azul, fontSize: 22, fontWeight: 700, mb: 2 }}>
          Vincular ao caso
        </Typography>
        <CartaoInfo icone={FolderOpenOutlined} rotulo="Caso" sx={{ mb: 2.5 }}>
          {caso.titulo} - {caso.assistido?.nome}
        </CartaoInfo>

        <CampoForm rotulo="Assistido" icone={PersonOutlined}>
          <LinhaPessoa nome={caso.assistido?.nome} detalhe="Definido na abertura do caso" />
        </CampoForm>

        <CampoForm rotulo="Alunos responsáveis" icone={PeopleOutlined}>
          {alunosIds.length === 0 && (
            <Typography sx={{ fontSize: 13, color: cores.cinzaTexto, mb: 1.5 }}>Nenhum aluno vinculado.</Typography>
          )}
          {alunosIds.map((id) => (
            <LinhaPessoa
              key={id}
              nome={nomeAluno(id)}
              detalhe={alunoPorId[id] ? detalheAluno(alunoPorId[id]) : null}
              onRemover={() => setAlunosIds((atual) => atual.filter((x) => x !== id))}
            />
          ))}
          <Button fullWidth variant="contained" onClick={() => setDialogo('alunos')} sx={{ minHeight: 44, fontSize: 16 }}>
            Adicionar aluno +
          </Button>
        </CampoForm>

        <CampoForm rotulo="Professor orientador" icone={PersonOutlined}>
          {professor ? (
            <LinhaPessoa nome={professor.nome} detalhe={professor.matricula ? `Matrícula ${mascararMatricula(professor.matricula)}` : null} />
          ) : (
            <Typography sx={{ fontSize: 13, color: cores.cinzaTexto, mb: 1 }}>Nenhum professor definido.</Typography>
          )}
          <Link component="button" type="button" onClick={() => setDialogo('professor')}
            sx={{ color: cores.vermelho, fontWeight: 700, fontSize: 14 }}>
            {professor ? 'Trocar professor' : 'Escolher professor'}
          </Link>
        </CampoForm>

        <Typography sx={{ fontSize: 12, color: cores.cinzaTexto, bgcolor: cores.fundoInfo, borderRadius: '6px', p: 1 }}>
          Cada caso tem um professor orientador e pelo menos um aluno responsável. O aluno e o professor só
          veem o caso depois do vínculo.
        </Typography>
      </Box>

      {(aviso || salvar.isError) && (
        <Alert severity="error" sx={{ mb: 2 }}>{aviso || mensagemDeErro(salvar.error)}</Alert>
      )}
      <BotoesFormulario rotulo="Salvar vínculos" rotuloEnviando="Salvando..." enviando={salvar.isPending}
        onCancelar={() => navigate(voltar)} />

      <DialogoEscolha
        aberto={dialogo === 'alunos'}
        titulo="Adicionar aluno"
        multiplo
        rotuloConfirmar="Adicionar"
        aviso="Alunos já vinculados a este caso não aparecem na lista."
        pessoas={(alunos.data ?? []).filter((u) => u.ativo && !alunosIds.includes(u.perfil_id))}
        onFechar={() => setDialogo(null)}
        onConfirmar={(ids) => {
          setAlunosIds((atual) => [...atual, ...ids])
          setDialogo(null)
        }}
      />
      <DialogoEscolha
        aberto={dialogo === 'professor'}
        titulo="Professor orientador"
        rotuloConfirmar="Escolher"
        pessoas={(professores.data ?? []).filter((u) => u.ativo && u.perfil_id !== professorId)}
        onFechar={() => setDialogo(null)}
        onConfirmar={([id]) => {
          setProfessorId(id)
          setDialogo(null)
        }}
      />
    </Box>
  )
}

export default function VincularCaso() {
  const { casoId } = useParams()
  const { data: caso, isPending, error } = useQuery({ queryKey: ['caso', casoId], queryFn: () => obterCaso(casoId) })

  return (
    <>
      <VoltarLink para={`/gestao/casos/${casoId}`}>Voltar</VoltarLink>
      {isPending && <CircularProgress size={24} />}
      {error && <Alert severity="error">{mensagemDeErro(error, 'Caso não encontrado.')}</Alert>}
      {caso?.situacao === 'encerrado' && (
        <Alert severity="info">Caso encerrado: reabra o caso antes de alterar os vínculos.</Alert>
      )}
      {caso && caso.situacao !== 'encerrado' && <FormVinculos key={caso.id} caso={caso} />}
    </>
  )
}