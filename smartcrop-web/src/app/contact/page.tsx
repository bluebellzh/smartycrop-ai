import { ComingSoon } from '@/components/shared/ComingSoon'
import { Mail } from 'lucide-react'

export const metadata = {
  title: 'Contact - SmartyCrop',
  description: 'Get in touch with the SmartyCrop team.',
}

export default function ContactPage() {
  return (
    <ComingSoon 
      title="Contact"
      description="Need help or have questions? Our contact form and support channels will be available soon."
      icon={<Mail className="w-16 h-16 text-white" />}
    />
  )
}