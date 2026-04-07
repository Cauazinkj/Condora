import { redirect } from 'next/navigation'

// O middleware já cuida do redirecionamento inteligente.
// Este redirect é só um fallback.
export default function Home() {
  redirect('/login')
}