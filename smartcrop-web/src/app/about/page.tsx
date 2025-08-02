import { ComingSoon } from '@/components/shared/ComingSoon'
import { Users } from 'lucide-react'

export const metadata = {
  title: 'About Us - SmartyCrop',
  description: 'Learn more about SmartyCrop and our mission to simplify image processing.',
}

export default function AboutPage() {
  return (
    <ComingSoon 
      title="About Us"
      description="Discover our story, meet our team, and learn about our mission to make professional image processing accessible to everyone."
      icon={<Users className="w-16 h-16 text-white" />}
    />
  )
}