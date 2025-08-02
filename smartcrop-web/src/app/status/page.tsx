import { ComingSoon } from '@/components/shared/ComingSoon'
import { Activity } from 'lucide-react'

export const metadata = {
  title: 'Status - SmartyCrop',
  description: 'Check the operational status of SmartyCrop services.',
}

export default function StatusPage() {
  return (
    <ComingSoon 
      title="Status"
      description="Real-time service status monitoring and incident reports will be available here soon."
      icon={<Activity className="w-16 h-16 text-white" />}
    />
  )
}