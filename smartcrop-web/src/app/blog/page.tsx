import { ComingSoon } from '@/components/shared/ComingSoon'
import { FileText } from 'lucide-react'

export const metadata = {
  title: 'Blog - SmartyCrop',
  description: 'Stay updated with the latest news, tutorials, and insights from SmartyCrop.',
}

export default function BlogPage() {
  return (
    <ComingSoon 
      title="Blog"
      description="Coming soon: Tips, tutorials, and updates about image processing, AI technology, and SmartyCrop features."
      icon={<FileText className="w-16 h-16 text-white" />}
    />
  )
}