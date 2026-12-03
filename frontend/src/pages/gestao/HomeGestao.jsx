import { Link as RouterLink } from 'react-router-dom'
import { Alert, Box, Button, Link, Typography } from '@mui/material'
import PersonOutlined from '@mui/icons-material/PersonOutlined'
import PeopleOutlined from '@mui/icons-material/PeopleOutlined'
import FolderOpenOutlined from '@mui/icons-material/FolderOpenOutlined'
import AccessTimeOutlined from '@mui/icons-material/AccessTimeOutlined'
import CalendarMonthOutlined from '@mui/icons-material/CalendarMonthOutlined'
import { useQuery } from '@tanstack/react-query'
import { useAuth } from '../../auth/useAuth'
import { obterDashboard } from '../../api/gestao'
import { cores } from '../../theme'
import { SITUACOES } from '../../utils/situacao'
import { mensagemDeErro } from '../../utils/erros'
import { TELEFONE_NPJ } from '../../config/npj'
import TituloSecao from '../../components/TituloSecao'
import CartaoNumero from '../../components/CartaoNumero'
import GraficoBarras from '../../components/GraficoBarras'

const ATALHOS = [
  { rotulo: 'Casos', para: '/gestao/casos' },
  { rotulo: 'Atendimentos', para: '/gestao/atendimentos' },
  { rotulo: 'Cadastros', para: '/gestao/cadastros' },
  { rotulo: 'Vínculos', para: '/gestao/casos?vinculos=1' },
]

export default function HomeGestao() {
  const { user } = useAuth()
  const { data: p, error } = useQuery({ queryKey: ['dashboard'], queryFn: () => obterDashboard() })

  const porSituacao = Object.entries(SITUACOES).map(([chave, s]) => ({
    rotulo: s.rotulo,
    valor: p?.casos.por_situacao[chave] ?? 0,
    cor: s.cor,
  }))
  const porProfessor = (p?.casos_por_professor ?? []).map((x) => ({ rotulo: x.nome, valor: x.total }))

  return (
    <>
      {/* Boas-vindas */}
      <Box
        sx={{
          display: 'flex', alignItems: 'center', gap: 1.5, p: 1.5, mb: 3,
          bgcolor: cores.branco, border: `1px solid ${cores.cinzaBorda}`, borderRadius: '12px',
        }}
      >
        <Box sx={{ width: 48, height: 48, borderRadius: '50%', bgcolor: cores.amarelo, display: 'grid', placeItems: 'center' }}>
          <PersonOutlined sx={{ color: cores.azul }} />
        </Box>
        <Box>
          <Typography sx={{ fontSize: 16, fontWeight: 700, color: '#000' }}>Olá, {user.nome}</Typography>
          <Typography sx={{ fontSize: 11, color: cores.cinzaTexto }}>Coordenação • Bem-vindo(a) de volta!</Typography>
        </Box>
      </Box>

      <TituloSecao>Painel da operação</TituloSecao>
      {error && <Alert severity="error" sx={{ mb: 2 }}>{mensagemDeErro(error)}</Alert>}
      <Box sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 1.5, mb: 3 }}>
        <CartaoNumero icone={PeopleOutlined} rotulo="Atendimentos no mês" valor={p?.atendimentos.no_periodo} />
        <CartaoNumero icone={FolderOpenOutlined} rotulo="Novos casos no mês" valor={p?.casos.novos_no_periodo} />
        <CartaoNumero icone={FolderOpenOutlined} rotulo="Casos ativos" valor={p?.casos.ativos} />
        <CartaoNumero icone={FolderOpenOutlined} rotulo="Casos encerrados" valor={p?.casos.encerrados} />
        <CartaoNumero icone={AccessTimeOutlined} rotulo="Atividades pendentes" valor={p?.atividades_pendentes} />
        <CartaoNumero icone={CalendarMonthOutlined} rotulo="Prazos próximos (7 dias)" valor={p?.prazos_proximos} />
      </Box>

      {/* Atalhos */}
      <Box sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 2.5, px: 3, mb: 2.5 }}>
        {ATALHOS.map((atalho) => (
          <Button
            key={atalho.rotulo}
            component={RouterLink}
            to={atalho.para}
            variant="contained"
            sx={{ minHeight: 56, borderRadius: '12px', fontSize: 16, textTransform: 'none' }}
          >
            {atalho.rotulo}
          </Button>
        ))}
      </Box>
      <Button
        component={RouterLink}
        to="/gestao/atendimentos/novo"
        fullWidth
        variant="contained"
        sx={{ minHeight: 52, borderRadius: '10px', fontSize: 16 /* TAMANHO DA FONTE do botão REGISTRAR */, mb: 4 }}
      >
        + Registrar atendimento inicial
      </Button>

      <TituloSecao>Casos por situação</TituloSecao>
      <GraficoBarras titulo="Casos por situação" itens={porSituacao} />

      <TituloSecao>Casos por professor</TituloSecao>
      <GraficoBarras titulo="Casos por professor" itens={porProfessor} vazio="Nenhum caso com professor definido." />

      <Box sx={{ borderTop: `1px solid ${cores.cinzaBorda}`, mt: 1, pt: 3, textAlign: 'center' }}>
        <Typography sx={{ color: cores.cinzaTexto, fontSize: 14 }}>Precisa de ajuda?</Typography>
        <Link href={`tel:${TELEFONE_NPJ.replace(/\D/g, '')}`} sx={{ color: cores.azul, fontWeight: 700, fontSize: 15 }}>
          Fale com o NPJ UNINASSAU!
        </Link>
      </Box>
    </>
  )
}