import { Navigate, Route, Routes } from 'react-router-dom'
import MobileFrame from './components/MobileFrame'
import ProtectedRoute from './auth/ProtectedRoute'
import { useAuth } from './auth/useAuth'
import { homeDoPerfil } from './auth/perfis'
import Login from './pages/Login'
import Home from './pages/Home'
import EsqueceuSenha from './pages/EsqueceuSenha'
import PrimeiroAcesso from './pages/PrimeiroAcesso'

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
          <Route path="/assistido" element={<Home titulo="Assistido" />} />
        </Route>
        <Route element={<ProtectedRoute roles={['aluno']} />}>
          <Route path="/aluno" element={<Home titulo="Aluno" />} />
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