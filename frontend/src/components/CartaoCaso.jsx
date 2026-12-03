import { Link as RouterLink } from 'react-router-dom'
import { Box, Button, Typography } from '@mui/material'
import { cores } from '../theme'
import { SITUACOES } from '../utils/situacao'
import { dataBr } from '../utils/formatar'
import ChipSituacao from './ChipSituacao'
import { usePortal } from '../auth/usePortal'

function Linha({ rotulo, children }) {
  return (
    <Typography sx={{ fontSize: 13 /* TAMANHO DA FONTE das linhas do cartão */, mb: 0.5 }}>
      <Box component="span" sx={{ color: cores.cinzaTexto /* COR do rótulo */ }}>
        {rotulo}:{' '}
      </Box>
      <Box component="span" sx={{ fontWeight: 600 }}>
        {children}
      </Box>
    </Typography>
  )
}

// Cartão de caso (Home e Meus casos). mostrarAutor: linha "Autor(a)" (só na Home).
export default function CartaoCaso({ caso, mostrarAutor = false, para, rotuloBotao = 'Ver detalhes do caso' }) {
  const { base, eProfessor, eGestao } = usePortal()
  const estilo = SITUACOES[caso.situacao] ?? SITUACOES.pendente
  const alunos = caso.alunos.map((a) => a.nome).join(' & ')
  return (
    <Box
      sx={{
        border: `1px solid ${cores.cinzaBorda}`,
        borderLeft: `4px solid ${estilo.cor}`, // COR da barra lateral (segue a situação)
        bgcolor: cores.branco,
        p: 1.5,
        mb: 2,
      }}
    >
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1 }}>
        <ChipSituacao situacao={caso.situacao} />
        <Typography sx={{ color: cores.cinzaTexto, fontSize: 11 /* TAMANHO DA FONTE do nº do processo */ }}>
          Proc. nº {caso.numero_processo ?? '—'}
        </Typography>
      </Box>
      <Typography
        sx={{ fontSize: 20 /* TAMANHO DA FONTE do título do caso */, fontWeight: 700, color: '#000', mb: 0.5 }}
      >
        {caso.titulo}
      </Typography>
      <Typography sx={{ color: cores.cinzaTexto, fontSize: 13, mb: 1.5 }}>
        Área: {caso.area ?? '—'}
      </Typography>
      {mostrarAutor && <Linha rotulo={eGestao ? 'Assistido' : 'Autor(a)'}>{caso.assistido?.nome}</Linha>}
      <Linha rotulo={eProfessor ? 'Aluno responsável' : caso.alunos.length > 1 ? 'Estagiários' : 'Estagiário'}>
      {alunos || '—'}
      </Linha>
      <Linha rotulo="Orientador">{caso.professor?.nome ?? 'A definir'}</Linha>
      <Linha rotulo="Abertura">{dataBr(caso.data_abertura)}</Linha>
      <Button
        component={RouterLink}
        to={para ?? `${base}/casos/${caso.id}`}
        fullWidth
        variant="outlined"
        sx={{
          mt: 1,
          borderRadius: 0,
          fontSize: 14, // TAMANHO DA FONTE do botão "VER DETALHES DO CASO"
          color: cores.azul, // COR do texto do botão
          bgcolor: cores.azulClaro, // COR de fundo do botão
          borderColor: cores.azul,
          '&:hover': { bgcolor: cores.azulClaro, borderColor: cores.azul },
        }}
      >
        {rotuloBotao}
      </Button>
    </Box>
  )
}