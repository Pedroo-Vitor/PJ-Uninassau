import { Box, Typography } from '@mui/material'
import { cores } from '../../theme'
import { dataBr } from '../../utils/formatar'
import { SITUACOES } from '../../utils/situacao'
import { PARTE_CONTRARIA, TELEFONE_NPJ, UNIDADE_ATENDIMENTO } from '../../config/npj'
import TituloSecao from '../../components/TituloSecao'

function Linha({ rotulo, children }) {
  return (
    <Typography sx={{ fontSize: 13 /* TAMANHO DA FONTE das linhas da Visão Geral */, lineHeight: 2 }}>
      <Box component="span" sx={{ color: cores.cinzaTexto /* COR do rótulo */, fontWeight: 600 }}>
        {rotulo}:{' '}
      </Box>
      {children}
    </Typography>
  )
}

function Telefone({ valor }) {
  if (!valor) return null
  return (
    <Typography sx={{ fontSize: 13, lineHeight: 2, pl: 2 }}>
      <Box component="span" sx={{ color: cores.cinzaTexto, fontWeight: 600 }}>• Telefone: </Box>
      {valor}
    </Typography>
  )
}

function Caixa({ children }) {
  return (
    <Box sx={{ border: `1px solid ${cores.cinzaBorda}`, bgcolor: cores.branco, p: 1.5, mb: 3 }}>
      {children}
    </Box>
  )
}

export default function VisaoGeral({ caso }) {
  return (
    <>
      <TituloSecao>Identificação do caso</TituloSecao>
      <Caixa>
        <Linha rotulo="Número do processo">Proc. nº {caso.numero_processo ?? '—'}</Linha>
        <Linha rotulo="Nome do caso">{caso.titulo}</Linha>
        <Linha rotulo="Área jurídica">{caso.area ?? '—'}</Linha>
        <Linha rotulo="Data de abertura">{dataBr(caso.data_abertura)}</Linha>
        <Linha rotulo="Situação atual">{SITUACOES[caso.situacao]?.rotulo ?? caso.situacao}</Linha>
      </Caixa>

      <TituloSecao>Resumo do processo</TituloSecao>
      <Caixa>
        <Linha rotulo="Ação / Objeto">{caso.descricao ?? '—'}</Linha>
        <Linha rotulo="Fórum / Vara">{caso.forum_vara ?? '—'}</Linha>
      </Caixa>

      <TituloSecao>Partes e equipe responsável</TituloSecao>
      <Caixa>
        <Linha rotulo="Autor(a)">{caso.assistido?.nome}</Linha>
        <Telefone valor={caso.assistido?.telefone} />
        <Linha rotulo="Parte contrária (Réu)">{PARTE_CONTRARIA}</Linha>
        {caso.alunos.map((aluno) => (
          <Box key={aluno.id}>
            <Linha rotulo="Aluno(a) responsável">{aluno.nome}</Linha>
            <Telefone valor={aluno.telefone} />
          </Box>
        ))}
        <Linha rotulo="Professor(a) orientador(a)">{caso.professor?.nome ?? 'A definir'}</Linha>
        <Telefone valor={caso.professor?.telefone} />
        <Linha rotulo="Unidade de atendimento">{UNIDADE_ATENDIMENTO}</Linha>
        <Telefone valor={TELEFONE_NPJ} />
      </Caixa>
    </>
  )
}