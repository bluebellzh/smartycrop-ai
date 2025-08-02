import { ComingSoon } from '@/components/shared/ComingSoon'
import { HelpCircle } from 'lucide-react'

export const metadata = {
  title: 'Help Center - SmartyCrop',
  description: 'Find answers to your questions about SmartyCrop.',
}

export default function HelpPage() {
  return (
    <ComingSoon 
      title="Help Center"
      description="Our comprehensive help center with FAQs, guides, and tutorials is being prepared to assist you."
      icon={<HelpCircle className="w-16 h-16 text-white" />}
    />
  )
}