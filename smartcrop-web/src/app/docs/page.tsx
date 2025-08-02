import { ComingSoon } from '@/components/shared/ComingSoon'
import { Book } from 'lucide-react'

export const metadata = {
  title: 'Documentation - SmartyCrop',
  description: 'Learn how to use SmartyCrop effectively with our comprehensive documentation.',
}

export default function DocsPage() {
  return (
    <ComingSoon 
      title="Documentation"
      description="Complete guides, tutorials, and reference documentation for all SmartyCrop features are being prepared."
      icon={<Book className="w-16 h-16 text-white" />}
    />
  )
}