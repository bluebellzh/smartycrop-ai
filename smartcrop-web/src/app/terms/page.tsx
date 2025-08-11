import { Navigation } from "@/components/marketing/Navigation";
import { Footer } from "@/components/marketing/Footer";
import {
  FileText,
  CheckCircle2,
  XCircle,
  AlertCircle,
  Scale,
  CreditCard,
  Shield,
  Users,
  Globe,
  Camera,
  MessageSquare,
  Gavel,
  ShieldAlert,
  Database,
} from "lucide-react";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "Terms of Service - SmartyCrop",
  description:
    "Read SmartyCrop&apos;s Terms of Service to understand your rights and responsibilities when using our AI-powered image processing service.",
};

const sections = [
  {
    id: "definitions",
    title: "1. Definitions and Interpretation",
    icon: FileText,
    content: [
      {
        subtitle: "Key Terms",
        items: [
          '"SmartyCrop", "we", "us", "our" refers to Cloveria Inc., a corporation registered in Ontario, Canada',
          '"Service" means the SmartyCrop website, API, mobile applications, and all related services',
          '"User", "you", "your" refers to any individual or entity using our Service',
          '"Content" means any images, text, or data uploaded to or processed by our Service',
          '"Commercial Use" means any use that directly or indirectly generates revenue',
          '"Non-Commercial Use" means personal use without monetary benefit',
          '"API" means our Application Programming Interface',
          '"Account" means your registered SmartyCrop user account',
        ],
      },
    ],
  },
  {
    id: "acceptance",
    title: "2. Acceptance of Terms",
    icon: CheckCircle2,
    content: [
      {
        text: "By accessing, browsing, or using SmartyCrop, you acknowledge that you have read, understood, and agree to be bound by these Terms of Service and all applicable laws and regulations. If you do not agree with any of these terms, you must not use our Service.",
      },
      {
        subtitle: "Eligibility",
        text: "You must be at least 16 years of age to use our Service. If you are under 18, you must have parental or guardian consent. By using SmartyCrop, you represent and warrant that you meet these eligibility requirements.",
      },
      {
        subtitle: "Modifications to Terms",
        text: "We reserve the right to update these Terms at any time. We will notify you of material changes via email or through the Service at least 30 days before they take effect. Your continued use after such modifications constitutes acceptance of the updated Terms.",
      },
    ],
  },
  {
    id: "service-description",
    title: "3. Service Description",
    icon: Camera,
    content: [
      {
        subtitle: "What We Provide",
        text: "SmartyCrop provides AI-powered image processing services including:",
        items: [
          "Background removal from images",
          "Icon extraction from grids and sprite sheets",
          "Portrait enhancement and background removal",
          "Object segmentation and extraction",
          "Batch processing capabilities",
          "API access for developers",
          "Cloud storage for processed images (temporary)",
        ],
      },
      {
        subtitle: "Service Availability",
        text: "While we strive for 99.9% uptime, we do not guarantee uninterrupted service. We may modify, suspend, or discontinue any part of the Service with reasonable notice.",
      },
    ],
  },
  {
    id: "user-accounts",
    title: "4. User Accounts and Registration",
    icon: Users,
    content: [
      {
        subtitle: "Account Creation",
        items: [
          "You must provide accurate, current, and complete information",
          "You are responsible for maintaining account security",
          "One person or entity may not maintain multiple free accounts",
          "You must immediately notify us of any unauthorized access",
          "We reserve the right to refuse service or terminate accounts",
        ],
      },
      {
        subtitle: "Account Responsibilities",
        text: "You are fully responsible for all activities that occur under your account, including content uploaded and actions taken by anyone you authorize to use your account.",
      },
    ],
  },
  {
    id: "usage-rules",
    title: "5. Acceptable Use Policy",
    icon: Shield,
    content: [
      {
        subtitle: "Permitted Uses",
        items: [
          "Processing images you own or have rights to use",
          "Commercial use with appropriate subscription plan",
          "Integration with your applications via our API",
          "Creating derivative works from your processed images",
          "Sharing processed images in accordance with applicable laws",
        ],
      },
      {
        subtitle: "Prohibited Uses",
        items: [
          "Processing illegal, harmful, or offensive content",
          "Violating any person's privacy or publicity rights",
          "Creating deepfakes or misleading content",
          "Circumventing usage limits or security measures",
          "Reverse engineering or copying our technology",
          "Reselling our Service without authorization",
          "Using automated systems to abuse the Service",
          "Processing content that infringes intellectual property rights",
          "Uploading malware or harmful code",
        ],
      },
    ],
  },
  {
    id: "content-policies",
    title: "6. Content Policies and Moderation",
    icon: ShieldAlert,
    content: [
      {
        subtitle: "Your Content",
        text: "You retain all rights to images you upload. By using our Service, you grant us a limited, non-exclusive license to process, store, and display your content solely for providing our services to you.",
      },
      {
        subtitle: "Content Restrictions",
        text: "You may not upload or process content that:",
        items: [
          "Contains nudity or sexual content",
          "Depicts violence or gore",
          "Promotes hate, discrimination, or harassment",
          "Violates privacy rights or contains personal information without consent",
          "Infringes copyrights, trademarks, or other intellectual property",
          "Contains illegal content or promotes illegal activities",
          "Is intended to deceive or defraud",
        ],
      },
      {
        subtitle: "Content Moderation",
        text: "We employ automated systems and human review to detect policy violations. We reserve the right to remove content, suspend processing, or terminate accounts for violations.",
      },
    ],
  },
  {
    id: "ai-specific-terms",
    title: "7. AI-Specific Terms and Limitations",
    icon: Globe,
    content: [
      {
        subtitle: "AI Processing",
        text: "Our Service uses artificial intelligence and machine learning technologies. You acknowledge that:",
        items: [
          "Results may vary and are not guaranteed to be perfect",
          "AI processing may occasionally produce unexpected results",
          "We continuously improve our algorithms and results may change",
          "You are responsible for reviewing and approving all processed content",
        ],
      },
      {
        subtitle: "AI-Generated Content Restrictions",
        text: "When using our AI features, you must not:",
        items: [
          "Create content that impersonates real persons without consent",
          "Generate misleading political or news content",
          "Remove or alter copyright or metadata information",
          "Create content for illegal or harmful purposes",
        ],
      },
    ],
  },
  {
    id: "payment-terms",
    title: "8. Payment Terms and Subscriptions",
    icon: CreditCard,
    content: [
      {
        subtitle: "Subscription Plans",
        items: [
          "Free tier includes watermarked results and limited monthly usage",
          "Paid plans remove watermarks and increase usage limits",
          "Subscriptions automatically renew unless cancelled",
          "Prices are in US dollars unless otherwise specified",
          "We may change prices with 30 days advance notice",
          "Applicable taxes will be added to all prices",
        ],
      },
      {
        subtitle: "Payment Processing",
        text: "We use third-party payment processors (Stripe) to handle billing. By providing payment information, you authorize us to charge your payment method for all fees incurred.",
      },
      {
        subtitle: "Refund Policy",
        text: "All sales are final. We do not offer refunds except where required by law. Unused credits do not expire but are non-transferable.",
      },
    ],
  },
  {
    id: "intellectual-property",
    title: "9. Intellectual Property Rights",
    icon: Shield,
    content: [
      {
        subtitle: "Our Intellectual Property",
        text: "SmartyCrop and its original content, features, functionality, and technology are owned by Cloveria Inc. and are protected by international copyright, trademark, patent, trade secret, and other intellectual property laws.",
      },
      {
        subtitle: "Your License to Use Our Service",
        text: "We grant you a limited, non-exclusive, non-transferable, revocable license to use our Service in accordance with these Terms.",
      },
      {
        subtitle: "Feedback and Suggestions",
        text: "Any feedback, suggestions, or ideas you provide about our Service become our property and may be used without compensation to you.",
      },
    ],
  },
  {
    id: "privacy-data",
    title: "10. Privacy and Data Protection",
    icon: Database,
    content: [
      {
        subtitle: "Data Collection and Use",
        text: "Our collection and use of personal information is governed by our Privacy Policy, which is incorporated into these Terms. We comply with Canadian privacy laws including PIPEDA.",
      },
      {
        subtitle: "Data Retention",
        items: [
          "Uploaded images are automatically deleted after 24 hours",
          "Processed results are stored for 30 days for registered users",
          "Account data is retained while your account is active",
          "We may retain anonymized data for analytics and improvement",
        ],
      },
    ],
  },
  {
    id: "disclaimers",
    title: "11. Disclaimers and Limitations of Liability",
    icon: AlertCircle,
    content: [
      {
        subtitle: "Service Disclaimer",
        text: 'THE SERVICE IS PROVIDED "AS IS" AND "AS AVAILABLE" WITHOUT WARRANTIES OF ANY KIND, EITHER EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, OR NON-INFRINGEMENT.',
      },
      {
        subtitle: "Limitation of Liability",
        text: "TO THE MAXIMUM EXTENT PERMITTED BY LAW, SMARTYCROP SHALL NOT BE LIABLE FOR ANY INDIRECT, INCIDENTAL, SPECIAL, CONSEQUENTIAL, OR PUNITIVE DAMAGES, OR ANY LOSS OF PROFITS OR REVENUES, WHETHER INCURRED DIRECTLY OR INDIRECTLY, OR ANY LOSS OF DATA, USE, GOODWILL, OR OTHER INTANGIBLE LOSSES.",
      },
      {
        subtitle: "Liability Cap",
        text: "IN NO EVENT SHALL OUR AGGREGATE LIABILITY EXCEED THE GREATER OF ONE HUNDRED US DOLLARS (USD $100) OR THE AMOUNT YOU PAID US IN THE TWELVE MONTHS PRECEDING THE CLAIM.",
      },
    ],
  },
  {
    id: "indemnification",
    title: "12. Indemnification",
    icon: Scale,
    content: [
      {
        text: "You agree to indemnify, defend, and hold harmless SmartyCrop, its officers, directors, employees, and agents from any claims, liabilities, damages, losses, costs, or expenses (including reasonable attorneys' fees) arising from:",
        items: [
          "Your use or misuse of the Service",
          "Your violation of these Terms",
          "Your violation of any rights of another party",
          "Your content or any content uploaded using your account",
        ],
      },
    ],
  },
  {
    id: "termination",
    title: "13. Termination and Suspension",
    icon: XCircle,
    content: [
      {
        subtitle: "Termination by You",
        text: "You may terminate your account at any time through your account settings. Termination does not entitle you to any refunds.",
      },
      {
        subtitle: "Termination by Us",
        text: "We may suspend or terminate your account immediately if:",
        items: [
          "You violate these Terms or our policies",
          "We suspect fraudulent, abusive, or illegal activity",
          "You fail to pay fees when due",
          "Required by law or legal process",
          "Continued use poses a risk to other users or our Service",
        ],
      },
      {
        subtitle: "Effect of Termination",
        items: [
          "Your right to use the Service immediately ceases",
          "We may delete your data after 30 days",
          "You remain liable for any outstanding fees",
          "Provisions meant to survive termination will remain in effect",
        ],
      },
    ],
  },
  {
    id: "dispute-resolution",
    title: "14. Dispute Resolution",
    icon: Gavel,
    content: [
      {
        subtitle: "Informal Resolution",
        text: "Before filing a claim, you agree to try to resolve disputes informally by contacting us at legal@smartycrop.com. Most disputes can be resolved informally within 30 days.",
      },
      {
        subtitle: "Binding Arbitration",
        text: "If informal resolution fails, disputes will be resolved through binding arbitration under the Arbitration Act (Ontario), except for disputes concerning intellectual property or seeking injunctive relief.",
      },
      {
        subtitle: "Class Action Waiver",
        text: "You agree to resolve disputes with us on an individual basis and waive any right to participate in class actions to the fullest extent permitted by law.",
      },
    ],
  },
  {
    id: "communications",
    title: "15. Communications and Notices",
    icon: MessageSquare,
    content: [
      {
        subtitle: "Electronic Communications",
        text: "By using our Service, you consent to receive electronic communications from us. These may include notices about your account, updates to our terms, and promotional messages (which you can opt out of).",
      },
      {
        subtitle: "Notice Requirements",
        text: "Legal notices must be sent to: legal@smartycrop.com or by mail to our registered office in Toronto, Ontario. Notices are effective upon receipt.",
      },
    ],
  },
  {
    id: "general-provisions",
    title: "16. General Provisions",
    icon: FileText,
    content: [
      {
        subtitle: "Entire Agreement",
        text: "These Terms, together with our Privacy Policy and any other policies referenced herein, constitute the entire agreement between you and SmartyCrop.",
      },
      {
        subtitle: "Severability",
        text: "If any provision of these Terms is found to be unenforceable, the remaining provisions will continue in full force and effect.",
      },
      {
        subtitle: "Waiver",
        text: "Our failure to enforce any right or provision of these Terms will not be considered a waiver of those rights.",
      },
      {
        subtitle: "Assignment",
        text: "You may not assign or transfer these Terms or your rights under them. We may assign our rights to any of our affiliates or successors.",
      },
    ],
  },
  {
    id: "governing-law",
    title: "17. Governing Law and Jurisdiction",
    icon: Scale,
    content: [
      {
        text: "These Terms are governed by the laws of the Province of Ontario and the federal laws of Canada applicable therein, without regard to conflict of law principles. The exclusive jurisdiction for any disputes will be the courts of Ontario, Canada, except for arbitrable disputes as outlined above.",
      },
      {
        subtitle: "International Users",
        text: "If you access our Service from outside Canada, you are responsible for compliance with local laws. You agree that your use of our Service will not violate any applicable laws in your jurisdiction.",
      },
    ],
  },
  {
    id: "special-provisions",
    title: "18. Special Provisions",
    icon: ShieldAlert,
    content: [
      {
        subtitle: "Quebec Residents",
        text: "For residents of Quebec, these Terms are also available in French. In case of any discrepancy, the French version shall prevail for Quebec residents.",
      },
      {
        subtitle: "EU/UK Residents",
        text: "If you are located in the European Union or United Kingdom, additional terms may apply as outlined in our Privacy Policy, including enhanced data protection rights under GDPR.",
      },
      {
        subtitle: "Accessibility",
        text: "We are committed to making our Service accessible. If you need these Terms in an alternative format, please contact us.",
      },
    ],
  },
];

export default function TermsPage() {
  return (
    <div className="flex flex-col min-h-screen">
      <Navigation />

      <main className="flex-1 bg-gradient-to-b from-indigo-50 via-white to-purple-50">
        {/* Hero Section */}
        <section className="pt-32 pb-16 px-4 sm:px-6 lg:px-8">
          <div className="max-w-4xl mx-auto">
            <div className="text-center">
              <div className="inline-flex items-center justify-center p-3 bg-gradient-to-r from-indigo-600 to-purple-600 rounded-2xl mb-6">
                <FileText className="h-8 w-8 text-white" />
              </div>
              <h1 className="text-4xl md:text-5xl font-bold text-gray-900 mb-6">
                Terms of Service
              </h1>
              <p className="text-xl text-gray-600 mb-4">
                Please read these terms carefully before using SmartyCrop
              </p>
              <p className="text-sm text-gray-500">
                Last Updated: {new Date().toLocaleDateString("en-US", {
                  month: "long",
                  day: "numeric",
                  year: "numeric",
                })} | Version 2.0
              </p>
            </div>
          </div>
        </section>

        {/* Table of Contents */}
        <section className="px-4 sm:px-6 lg:px-8 pb-8">
          <div className="max-w-4xl mx-auto">
            <div className="bg-white rounded-2xl shadow-sm border border-gray-200 p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">
                Table of Contents
              </h2>
              <div className="grid md:grid-cols-2 gap-2">
                {sections.map((section) => (
                  <a
                    key={section.id}
                    href={`#${section.id}`}
                    className="text-sm text-gray-600 hover:text-indigo-600 py-1"
                  >
                    {section.title}
                  </a>
                ))}
              </div>
            </div>
          </div>
        </section>

        {/* Introduction */}
        <section className="px-4 sm:px-6 lg:px-8 pb-8">
          <div className="max-w-4xl mx-auto">
            <div className="prose prose-lg max-w-none">
              <p className="text-gray-600 leading-relaxed">
                Welcome to SmartyCrop (&quot;SmartyCrop&quot;, &quot;we&quot;, &quot;us&quot;, or &quot;our&quot;). 
                These Terms of Service (&quot;Terms&quot;) constitute a legally binding agreement 
                between you and Cloveria Inc., a corporation incorporated under the laws 
                of Ontario, Canada, concerning your access to and use of the SmartyCrop 
                website, mobile applications, API, and any other software or services 
                offered by SmartyCrop (collectively, the &quot;Service&quot;).
              </p>
              <p className="text-gray-600 leading-relaxed mt-4">
                By accessing or using our Service, you agree to be bound by these Terms. 
                If you disagree with any part of these terms, then you may not access the Service.
              </p>
            </div>
          </div>
        </section>

        {/* Terms Sections */}
        <section className="px-4 sm:px-6 lg:px-8 pb-20">
          <div className="max-w-4xl mx-auto">
            {sections.map((section) => (
              <div 
                key={section.id} 
                id={section.id}
                className="mb-12 scroll-mt-24"
              >
                <div className="flex items-start gap-4 mb-6">
                  <div className="p-2 bg-gradient-to-r from-indigo-600 to-purple-600 rounded-lg flex-shrink-0">
                    <section.icon className="h-6 w-6 text-white" />
                  </div>
                  <h2 className="text-2xl font-bold text-gray-900">
                    {section.title}
                  </h2>
                </div>

                <div className="ml-14 space-y-6">
                  {section.content.map((item, itemIndex) => (
                    <div key={itemIndex}>
                      {'subtitle' in item && item.subtitle && (
                        <h3 className="text-lg font-semibold text-gray-800 mb-3">
                          {item.subtitle}
                        </h3>
                      )}
                      {'text' in item && item.text && (
                        <p
                          className={`text-gray-600 leading-relaxed ${
                            'subtitle' in item && item.subtitle ? "" : "mb-4"
                          }`}
                        >
                          {item.text}
                        </p>
                      )}
                      {'items' in item && item.items && (
                        <ul className="space-y-2">
                          {item.items.map((listItem, listIndex) => (
                            <li
                              key={listIndex}
                              className="flex items-start gap-2"
                            >
                              <span className="text-purple-600 mt-1">•</span>
                              <span className="text-gray-600">{listItem}</span>
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            ))}

            {/* Contact Section */}
            <div className="space-y-8 mt-16">
              <div className="p-8 bg-gradient-to-r from-indigo-50 to-purple-50 rounded-2xl">
                <h2 className="text-2xl font-bold text-gray-900 mb-4">
                  Contact Information
                </h2>
                <p className="text-gray-600 mb-4">
                  If you have any questions about these Terms of Service, please contact us:
                </p>
                <div className="space-y-2">
                  <p className="text-gray-600">
                    <span className="font-semibold">Email:</span>{" "}
                    <a
                      href="mailto:legal@smartycrop.com"
                      className="text-purple-600 hover:text-purple-700"
                    >
                      legal@smartycrop.com
                    </a>
                  </p>
                  <p className="text-gray-600">
                    <span className="font-semibold">Mail:</span> Cloveria Inc., 
                    123 King Street West, Suite 1000, Toronto, ON M5H 1A1, Canada
                  </p>
                  <p className="text-gray-600">
                    <span className="font-semibold">Phone:</span> +1 (647) 555-0123
                  </p>
                </div>
              </div>

              {/* Compliance Section */}
              <div className="p-8 bg-gradient-to-r from-purple-50 to-indigo-50 rounded-2xl">
                <h2 className="text-2xl font-bold text-gray-900 mb-4">
                  Regulatory Compliance
                </h2>
                <p className="text-gray-600 mb-4">
                  SmartyCrop complies with applicable Canadian laws and regulations, including:
                </p>
                <ul className="space-y-2">
                  <li className="flex items-start gap-2">
                    <span className="text-purple-600 mt-1">•</span>
                    <span className="text-gray-600">
                      Personal Information Protection and Electronic Documents Act (PIPEDA)
                    </span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="text-purple-600 mt-1">•</span>
                    <span className="text-gray-600">
                      Canada&apos;s Anti-Spam Legislation (CASL)
                    </span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="text-purple-600 mt-1">•</span>
                    <span className="text-gray-600">
                      Consumer Protection Act (Ontario)
                    </span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="text-purple-600 mt-1">•</span>
                    <span className="text-gray-600">
                      Accessibility for Ontarians with Disabilities Act (AODA)
                    </span>
                  </li>
                </ul>
              </div>
            </div>

            {/* Agreement Notice */}
            <div className="mt-12 p-6 border-2 border-purple-200 rounded-xl text-center">
              <p className="text-sm text-gray-600">
                By using SmartyCrop, you acknowledge that you have read,
                understood, and agree to be bound by these Terms of Service and
                our Privacy Policy. These Terms constitute the entire agreement
                between you and SmartyCrop regarding the use of our Service.
              </p>
              <p className="text-xs text-gray-500 mt-4">
                These Terms of Service are available in both English and French.
                La version française de ces conditions d&apos;utilisation est disponible sur demande.
              </p>
            </div>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  );
}