import { ComingSoon } from '@/components/shared/ComingSoon'
import { GitCommit } from 'lucide-react'

export const metadata = {
  title: 'Changelog - SmartyCrop',
  description: 'Track updates, new features, and improvements to SmartyCrop.',
}

export default function ChangelogPage() {
  return (
    <ComingSoon 
      title="Changelog"
      description="Stay updated with our latest features, improvements, and bug fixes. Full changelog coming soon."
      icon={<GitCommit className="w-16 h-16 text-white" />}
    />
  )
}