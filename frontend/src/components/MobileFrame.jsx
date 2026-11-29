import { Box } from '@mui/material'

export default function MobileFrame({ children }) {
  return (
    <Box
      sx={{
        minHeight: '100dvh',
        bgcolor: 'grey.200',
        display: 'flex',
        justifyContent: 'center',
      }}
    >
      <Box
        sx={{
          width: '100%',
          maxWidth: 430,
          minHeight: '100dvh',
          bgcolor: 'background.default',
          display: 'flex',
          flexDirection: 'column',
          boxShadow: { sm: 3 },
        }}
      >
        {children}
      </Box>
    </Box>
  )
}