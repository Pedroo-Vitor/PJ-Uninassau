import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { Box, CircularProgress } from '@mui/material'
import { useAuth } from './useAuth'
import { homeDoPerfil } from './perfis'

export default function ProtectedRoute({ roles, children }) {
  const { user, carregando } = useAuth()
  const location = useLocation()

  if (carregando) {
    return (
      <Box sx={{ flex: 1, display: 'grid', placeItems: 'center' }}>
        <CircularProgress />
      </Box>
    )
  }
  if (!user) {
    return <Navigate to="/login" replace state={{ de: location }} />
  }
  if (roles && !roles.includes(user.perfil)) {
    // Perfil errado: manda para a home do próprio perfil.
    return <Navigate to={homeDoPerfil(user.perfil)} replace />
  }
  return children ?? <Outlet />
}