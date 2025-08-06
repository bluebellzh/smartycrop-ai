import { Navigation } from "@/components/marketing/Navigation"
import { Footer } from "@/components/marketing/Footer"
import { Shield, Lock, Eye, UserCheck, Database, Globe, Mail, Clock } from "lucide-react"

export const metadata = {
  title: 'Privacy Policy - SmartyCrop',
  description: 'Learn how SmartyCrop protects your privacy and handles your personal data.',
}

const sections = [
  {
    id: "information-collection",
    title: "Information We Collect",
    icon: Database,
    content: [
      {
        subtitle: "Information You Provide",
        items: [
          "Account information (name, email address, password)",
          "Profile information (display name, profile picture)",
          "Payment information (processed securely through our payment providers)",
          "Communications (when you contact our support team)"
        ]
      },
      {
        subtitle: "Information We Collect Automatically",
        items: [
          "Usage data (features used, processing history)",
          "Device information (browser type, operating system)",
          "Log data (IP address, access times, pages viewed)",
          "Cookies and similar tracking technologies"
        ]
      }
    ]
  },
  {
    id: "information-use",
    title: "How We Use Your Information",
    icon: UserCheck,
    content: [
      {
        subtitle: "We use your information to:",
        items: [
          "Provide and maintain our image processing services",
          "Process your transactions and manage subscriptions",
          "Send service-related emails and updates",
          "Improve and personalize your experience",
          "Analyze usage patterns to enhance our features",
          "Comply with legal obligations and protect our rights"
        ]
      }
    ]
  },
  {
    id: "information-sharing",
    title: "Information Sharing",
    icon: Globe,
    content: [
      {
        subtitle: "We do not sell your personal information. We share information only:",
        items: [
          "With your consent or at your direction",
          "With service providers who assist our operations",
          "To comply with legal obligations or court orders",
          "To protect rights, property, or safety",
          "In connection with a merger or acquisition"
        ]
      }
    ]
  },
  {
    id: "data-security",
    title: "Data Security",
    icon: Lock,
    content: [
      {
        subtitle: "We implement industry-standard security measures:",
        items: [
          "Encryption of data in transit and at rest",
          "Regular security assessments and updates",
          "Access controls and authentication mechanisms",
          "Secure data centers with physical safeguards",
          "Employee training on data protection"
        ]
      }
    ]
  },
  {
    id: "your-rights",
    title: "Your Rights",
    icon: Shield,
    content: [
      {
        subtitle: "You have the right to:",
        items: [
          "Access your personal information",
          "Correct inaccurate information",
          "Delete your account and associated data",
          "Export your data in a portable format",
          "Opt-out of marketing communications",
          "Request restriction of processing"
        ]
      }
    ]
  },
  {
    id: "data-retention",
    title: "Data Retention",
    icon: Clock,
    content: [
      {
        subtitle: "We retain your information:",
        items: [
          "As long as your account is active",
          "As necessary to provide our services",
          "To comply with legal obligations",
          "To resolve disputes and enforce agreements",
          "Processed images are automatically deleted after 30 days"
        ]
      }
    ]
  }
]

export default function PrivacyPage() {
  return (
    <div className="flex flex-col min-h-screen">
      <Navigation />
      
      <main className="flex-1 bg-gradient-to-b from-indigo-50 via-white to-purple-50">
        {/* Hero Section */}
        <section className="pt-32 pb-16 px-4 sm:px-6 lg:px-8">
          <div className="max-w-4xl mx-auto">
            <div className="text-center">
              <div className="inline-flex items-center justify-center p-3 bg-gradient-to-r from-indigo-600 to-purple-600 rounded-2xl mb-6">
                <Eye className="h-8 w-8 text-white" />
              </div>
              <h1 className="text-4xl md:text-5xl font-bold text-gray-900 mb-6">
                Privacy Policy
              </h1>
              <p className="text-xl text-gray-600 mb-4">
                Your privacy is fundamental to how we build SmartyCrop
              </p>
              <p className="text-sm text-gray-500">
                Last updated: {new Date().toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' })}
              </p>
            </div>
          </div>
        </section>

        {/* Introduction */}
        <section className="px-4 sm:px-6 lg:px-8 pb-8">
          <div className="max-w-4xl mx-auto">
            <div className="prose prose-lg max-w-none">
              <p className="text-gray-600 leading-relaxed">
                At SmartyCrop, we take your privacy seriously. This Privacy Policy explains how we collect, 
                use, disclose, and safeguard your information when you use our AI-powered image processing 
                service. We are committed to protecting your personal information and your right to privacy.
              </p>
            </div>
          </div>
        </section>

        {/* Policy Sections */}
        <section className="px-4 sm:px-6 lg:px-8 pb-20">
          <div className="max-w-4xl mx-auto">
            {sections.map((section) => (
              <div key={section.id} className="mb-12">
                <div className="flex items-start gap-4 mb-6">
                  <div className="p-2 bg-gradient-to-r from-indigo-600 to-purple-600 rounded-lg flex-shrink-0">
                    <section.icon className="h-6 w-6 text-white" />
                  </div>
                  <h2 className="text-2xl font-bold text-gray-900">
                    {section.title}
                  </h2>
                </div>
                
                {section.content.map((subsection, subIndex) => (
                  <div key={subIndex} className="ml-14 mb-6">
                    <h3 className="text-lg font-semibold text-gray-800 mb-3">
                      {subsection.subtitle}
                    </h3>
                    <ul className="space-y-2">
                      {subsection.items.map((item, itemIndex) => (
                        <li key={itemIndex} className="flex items-start gap-2">
                          <span className="text-purple-600 mt-1">•</span>
                          <span className="text-gray-600">{item}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            ))}

            {/* Contact Section */}
            <div className="mt-16 p-8 bg-gradient-to-r from-indigo-50 to-purple-50 rounded-2xl">
              <div className="flex items-start gap-4">
                <div className="p-2 bg-gradient-to-r from-indigo-600 to-purple-600 rounded-lg flex-shrink-0">
                  <Mail className="h-6 w-6 text-white" />
                </div>
                <div>
                  <h2 className="text-2xl font-bold text-gray-900 mb-4">
                    Contact Us About Privacy
                  </h2>
                  <p className="text-gray-600 mb-4">
                    If you have questions or concerns about this Privacy Policy or our data practices, 
                    please contact our privacy team:
                  </p>
                  <div className="space-y-2">
                    <p className="text-gray-600">
                      <span className="font-semibold">Email:</span>{" "}
                      <a href="mailto:privacy@smartycrop.com" className="text-purple-600 hover:text-purple-700">
                        privacy@smartycrop.com
                      </a>
                    </p>
                  </div>
                </div>
              </div>
            </div>

            {/* Updates Notice */}
            <div className="mt-8 text-center">
              <p className="text-sm text-gray-500">
                We may update this Privacy Policy from time to time. We will notify you of any changes 
                by posting the new Privacy Policy on this page and updating the &quot;Last updated&quot; date.
              </p>
            </div>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  )
}