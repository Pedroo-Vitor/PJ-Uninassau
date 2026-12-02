import { useRef, useState } from 'react'
import { Alert, Box, Button, CircularProgress, IconButton, Typography } from '@mui/material'
import CloseOutlined from '@mui/icons-material/CloseOutlined'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import {
  anexarDocumento,
  baixarDocumento,
  listarDocumentos,
  removerDocumento,
} from '../../api/documentos'
import { cores } from '../../theme'
import { dataBr, tamanhoBr } from '../../utils/formatar'
import { errosDeCampo, mensagemDeErro } from '../../utils/erros'
import { ESTADOS_DOCUMENTO } from '../../utils/situacao'
import TituloSecao from '../../components/TituloSecao'

const LIMITE_MB = 16 // o backend também recusa acima disso
const EXTENSOES = '.pdf,.jpg,.jpeg,.png,.docx,.doc'

function SeloStatus({ status }) {
  const estilo = ESTADOS_DOCUMENTO[status] ?? ESTADOS_DOCUMENTO.em_analise
  return (
    <Box
      component="span"
      sx={{
        border: `1px solid ${estilo.cor}`, // COR da borda do selo de status
        color: estilo.cor,
        bgcolor: estilo.fundo,
        fontSize: 12, // TAMANHO DA FONTE do selo de status
        fontWeight: 700,
        px: 1.5,
        py: 0.5,
      }}
    >
      {estilo.rotulo}
    </Box>
  )
}

export default function AbaDocumentos({ casoId, podeAnexar }) {
  const queryClient = useQueryClient()
  const seletor = useRef(null)
  const [erroLocal, setErroLocal] = useState('')
  const [erroAcao, setErroAcao] = useState('')
  const chave = ['documentos', casoId]

  const { data, isPending, error } = useQuery({
    queryKey: chave,
    queryFn: () => listarDocumentos(casoId),
  })
  const atualizar = () => queryClient.invalidateQueries({ queryKey: chave })
  const enviar = useMutation({ mutationFn: (arquivo) => anexarDocumento(casoId, arquivo), onSuccess: atualizar })
  const remover = useMutation({ mutationFn: (id) => removerDocumento(casoId, id), onSuccess: atualizar })

  function aoEscolher(evento) {
    const arquivo = evento.target.files?.[0]
    evento.target.value = '' // permite escolher o mesmo arquivo de novo
    setErroLocal('')
    setErroAcao('')
    enviar.reset()
    if (!arquivo) return
    if (arquivo.size > LIMITE_MB * 1024 * 1024) {
      setErroLocal(`O arquivo excede o limite de ${LIMITE_MB} MB.`)
      return
    }
    enviar.mutate(arquivo)
  }

  async function baixar(documento) {
    setErroAcao('')
    try {
      await baixarDocumento(casoId, documento)
    } catch {
      setErroAcao('Não foi possível baixar o arquivo. Tente novamente.')
    }
  }

  function aoRemover(documento) {
    if (window.confirm(`Remover "${documento.nome}"?`)) remover.mutate(documento.id)
  }

  const mensagemErro =
    erroLocal ||
    (enviar.isError ? (errosDeCampo(enviar.error).arquivo ?? mensagemDeErro(enviar.error)) : '') ||
    erroAcao ||
    (remover.isError ? mensagemDeErro(remover.error) : '')

  return (
    <>
      {podeAnexar && (
        <>
          <input ref={seletor} type="file" hidden accept={EXTENSOES} onChange={aoEscolher} />
          <Button
            fullWidth
            variant="contained"
            disabled={enviar.isPending}
            onClick={() => seletor.current?.click()}
            sx={{ minHeight: 64, borderRadius: '12px', flexDirection: 'column', textTransform: 'none', fontSize: 18, mb: 3 }}
          >
            {enviar.isPending ? 'Enviando...' : 'Anexar novo documento +'}
            <Typography component="span" sx={{ fontSize: 9, opacity: 0.7, fontWeight: 400 }}>
              (PDF, JPG, JPEG, PNG, DOCX, DOC)
            </Typography>
          </Button>
        </>
      )}

      {mensagemErro && <Alert severity="error" sx={{ mb: 2 }}>{mensagemErro}</Alert>}

      <TituloSecao>Documentos anexados</TituloSecao>
      {isPending && <CircularProgress size={24} />}
      {error && <Alert severity="error">{mensagemDeErro(error)}</Alert>}
      {data?.itens.length === 0 && (
        <Typography sx={{ color: cores.cinzaTexto, fontSize: 13 }}>Nenhum documento anexado.</Typography>
      )}

      {data?.itens.map((d) => (
        <Box key={d.id} sx={{ border: `1px solid ${cores.cinzaBorda}`, bgcolor: cores.branco, p: 1.5, mb: 2 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 1 }}>
            <Typography sx={{ fontSize: 16 /* TAMANHO DA FONTE do nome do arquivo */, fontWeight: 700, color: '#000', wordBreak: 'break-word' }}>
              {d.nome}
            </Typography>
            {d.pode_remover && (
              <IconButton
                aria-label="Remover documento"
                size="small"
                disabled={remover.isPending}
                onClick={() => aoRemover(d)}
                sx={{ color: cores.vermelho, mt: -0.5, mr: -0.5 }}
              >
                <CloseOutlined fontSize="small" />
              </IconButton>
            )}
          </Box>
          <Typography sx={{ fontSize: 12, color: cores.cinzaTexto, mt: 0.5 }}>
            Enviado por {d.enviado_por ?? '—'}
          </Typography>
          <Typography sx={{ fontSize: 12, color: cores.cinzaTexto }}>
            {dataBr(d.criado_em)} • {tamanhoBr(d.tamanho)}
          </Typography>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mt: 1.5 }}>
            <Button
              variant="contained"
              onClick={() => baixar(d)}
              sx={{ minHeight: 32, borderRadius: 0, fontSize: 13, px: 2.5, textTransform: 'none' }}
            >
              Baixar
            </Button>
            <SeloStatus status={d.status} />
          </Box>
        </Box>
      ))}
    </>
  )
}