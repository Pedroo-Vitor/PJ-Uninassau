import { Navigate, Route, Routes } from 'react-router-dom'
import MobileFrame from './components/MobileFrame'
import LayoutPortal from './components/LayoutPortal'
import ProtectedRoute from './auth/ProtectedRoute'
import { useAuth } from './auth/useAuth'
import { homeDoPerfil } from './auth/perfis'
import Login from './pages/Login'
import Home from './pages/Home'
import EsqueceuSenha from './pages/EsqueceuSenha'
import PrimeiroAcesso from './pages/PrimeiroAcesso'
import HomeAluno from './pages/aluno/HomeAluno'
import MeusCasos from './pages/aluno/MeusCasos'
import DetalheCaso from './pages/aluno/DetalheCaso'
import RegistrarAtendimento from './pages/aluno/RegistrarAtendimento'
import VisualizarAtendimento from './pages/aluno/VisualizarAtendimento'
import AbaAtividades from './pages/aluno/AbaAtividades'
import AbaOrientacoes from './pages/aluno/AbaOrientacoes'
import AbaEventos from './pages/aluno/AbaEventos'
import PaginaLista from './pages/aluno/PaginaLista'
import VisualizarAtividade from './pages/aluno/VisualizarAtividade'
import VisualizarOrientacao from './pages/aluno/VisualizarOrientacao'
import HomeAssistido from './pages/assistido/HomeAssistido'

// Só renderiza dentro de ProtectedRoute, então user sempre existe aqui.
function Raiz() {
  const { user } = useAuth()
  return <Navigate to={homeDoPerfil(user.perfil)} replace />
}

export default function App() {
  return (
    <MobileFrame>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/esqueceu-senha" element={<EsqueceuSenha />} />
        <Route path="/primeiro-acesso" element={<PrimeiroAcesso />} />

        <Route element={<ProtectedRoute />}>
          <Route path="/" element={<Raiz />} />
        </Route>

        <Route element={<ProtectedRoute roles={['assistido']} />}>
          <Route element={<LayoutPortal />}>
            <Route path="/assistido" element={<HomeAssistido />} />
            <Route path="/assistido/casos" element={<MeusCasos />} />
            <Route path="/assistido/casos/:casoId/atendimentos/:atendimentoId" element={<VisualizarAtendimento />} />
            <Route path="/assistido/casos/:casoId/:aba?" element={<DetalheCaso />} />
          </Route>
        </Route>

        <Route element={<ProtectedRoute roles={['aluno']} />}>
          <Route element={<LayoutPortal />}>
            <Route path="/aluno" element={<HomeAluno />} />
            <Route path="/aluno/casos" element={<MeusCasos />} />
            <Route path="/aluno/casos/:casoId/atendimentos/novo" element={<RegistrarAtendimento />} />
            <Route path="/aluno/casos/:casoId/atendimentos/:atendimentoId" element={<VisualizarAtendimento />} />
            <Route path="/aluno/casos/:casoId/atividades/:atividadeId" element={<VisualizarAtividade />} />
            <Route path="/aluno/casos/:casoId/orientacoes/:orientacaoId" element={<VisualizarOrientacao />} />
            <Route path="/aluno/casos/:casoId/:aba?" element={<DetalheCaso />} />
            <Route path="/aluno/atividades" element={<PaginaLista><AbaAtividades titulo="Minhas atividades" /></PaginaLista>} />
            <Route path="/aluno/orientacoes" element={<PaginaLista><AbaOrientacoes titulo="Orientações dos professores" /></PaginaLista>} />
            <Route path="/aluno/eventos" element={<PaginaLista><AbaEventos titulo="Todos os eventos" /></PaginaLista>} />
          </Route>
        </Route>

        <Route element={<ProtectedRoute roles={['professor']} />}>
          <Route path="/professor" element={<Home titulo="Professor" />} />
        </Route>
        <Route element={<ProtectedRoute roles={['gestao']} />}>
          <Route path="/gestao" element={<Home titulo="Gestão" />} />
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </MobileFrame>
  )
}