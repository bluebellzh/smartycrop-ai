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
} from "lucide-react";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "Terms of Service - SmartyCrop",
  description:
    "Read SmartyCrop's Terms of Service to understand your rights and responsibilities when using our AI-powered image processing service.",
};

const sections = [
  {
    id: "acceptance",
    title: "Acceptance of Terms",
    icon: CheckCircle2,
    content: [
      {
        text: "By accessing or using SmartyCrop, you agree to be bound by these Terms of Service and all applicable laws and regulations. If you do not agree with any of these terms, you are prohibited from using or accessing our service.",
      },
      {
        text: "We reserve the right to update or modify these terms at any time without prior notice. Your continued use of SmartyCrop after any such changes constitutes your acceptance of the new Terms of Service.",
      },
    ],
  },
  {
    id: "use-license",
    title: "Use License & Restrictions",
    icon: Scale,
    content: [
      {
        subtitle: "Permitted Use",
        items: [
          "Personal and commercial use of processed images",
          "Integration with your applications via our API",
          "Sharing processed images in accordance with applicable laws",
          "Creating derivative works from your processed images",
        ],
      },
      {
        subtitle: "Prohibited Use",
        items: [
          "Reverse engineering or attempting to extract source code",
          "Using the service for illegal or unauthorized purposes",
          "Uploading content that violates intellectual property rights",
          "Attempting to bypass usage limits or security measures",
          "Reselling or redistributing the service without authorization",
          "Processing inappropriate or harmful content",
        ],
      },
    ],
  },
  {
    id: "account-responsibilities",
    title: "Account Responsibilities",
    icon: Users,
    content: [
      {
        subtitle: "You are responsible for:",
        items: [
          "Maintaining the confidentiality of your account credentials",
          "All activities that occur under your account",
          "Notifying us immediately of any unauthorized use",
          "Ensuring your account information is accurate and current",
          "Complying with all applicable laws in your jurisdiction",
        ],
      },
    ],
  },
  {
    id: "intellectual-property",
    title: "Intellectual Property",
    icon: Shield,
    content: [
      {
        subtitle: "Your Content",
        text: "You retain all rights to the images you upload and process through SmartyCrop. By using our service, you grant us a limited license to process and temporarily store your images solely for the purpose of providing our services.",
      },
      {
        subtitle: "Our Property",
        text: "The SmartyCrop service, including its original content, features, and functionality, is and will remain the exclusive property of SmartyCrop and its licensors. Our service is protected by copyright, trademark, and other intellectual property laws.",
      },
    ],
  },
  {
    id: "payment-terms",
    title: "Payment & Subscriptions",
    icon: CreditCard,
    content: [
      {
        subtitle: "Subscription Plans",
        items: [
          "Subscriptions are billed in advance on a monthly or annual basis",
          "All fees are non-refundable except as required by law",
          "We reserve the right to change pricing with 30 days notice",
          "Failure to pay may result in service suspension",
        ],
      },
      {
        subtitle: "Free Trial",
        items: [
          "Free trial terms vary based on the promotion",
          "Credit card may be required for trial activation",
          "You can cancel anytime during the trial period",
          "After trial ends, regular subscription fees apply",
        ],
      },
    ],
  },
  {
    id: "limitations",
    title: "Limitations of Liability",
    icon: AlertCircle,
    content: [
      {
        text: "IN NO EVENT SHALL SMARTYCROP OR ITS SUPPLIERS BE LIABLE FOR ANY DAMAGES (INCLUDING, WITHOUT LIMITATION, DAMAGES FOR LOSS OF DATA OR PROFIT, OR DUE TO BUSINESS INTERRUPTION) ARISING OUT OF THE USE OR INABILITY TO USE SMARTYCROP, EVEN IF SMARTYCROP HAS BEEN NOTIFIED OF THE POSSIBILITY OF SUCH DAMAGE.",
      },
      {
        text: "Some jurisdictions do not allow limitations on implied warranties or liability for incidental or consequential damages, so these limitations may not apply to you.",
      },
    ],
  },
  {
    id: "termination",
    title: "Termination",
    icon: XCircle,
    content: [
      {
        subtitle: "We may terminate or suspend your account:",
        items: [
          "For violations of these Terms of Service",
          "For suspected fraudulent, abusive, or illegal activity",
          "For extended periods of inactivity",
          "For non-payment of fees when due",
          "At our sole discretion with or without notice",
        ],
      },
      {
        subtitle: "Upon termination:",
        items: [
          "Your right to use the service will immediately cease",
          "We may delete your account data after 30 days",
          "Provisions that should survive will remain in effect",
          "You remain liable for any outstanding fees",
        ],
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
                Effective Date:{" "}
                {new Date().toLocaleDateString("en-US", {
                  month: "long",
                  day: "numeric",
                  year: "numeric",
                })}
              </p>
            </div>
          </div>
        </section>

        {/* Introduction */}
        <section className="px-4 sm:px-6 lg:px-8 pb-8">
          <div className="max-w-4xl mx-auto">
            <div className="prose prose-lg max-w-none">
              <p className="text-gray-600 leading-relaxed">
                Welcome to SmartyCrop. These Terms of Service ("Terms") govern
                your use of our AI-powered image processing service, including
                our website, API, and any related services (collectively, the
                "Service"). By using SmartyCrop, you agree to these Terms.
              </p>
            </div>
          </div>
        </section>

        {/* Terms Sections */}
        <section className="px-4 sm:px-6 lg:px-8 pb-20">
          <div className="max-w-4xl mx-auto">
            {sections.map((section, index) => (
              <div key={section.id} className="mb-12">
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
                      {item.subtitle && (
                        <h3 className="text-lg font-semibold text-gray-800 mb-3">
                          {item.subtitle}
                        </h3>
                      )}
                      {item.text && (
                        <p
                          className={`text-gray-600 leading-relaxed ${item.subtitle ? "" : "mb-4"}`}
                        >
                          {item.text}
                        </p>
                      )}
                      {item.items && (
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

            {/* Additional Sections */}
            <div className="space-y-8 mt-12">
              <div className="p-8 bg-gradient-to-r from-indigo-50 to-purple-50 rounded-2xl">
                <h2 className="text-2xl font-bold text-gray-900 mb-4">
                  Governing Law
                </h2>
                <p className="text-gray-600">
                  These Terms shall be governed and construed in accordance with
                  the laws of the Province of Ontario and the federal laws of
                  Canada applicable therein, without regard to its conflict of
                  law provisions. Any legal action or proceeding arising under
                  these Terms will be brought exclusively in the courts located
                  in Ontario, Canada.
                </p>
              </div>

              <div className="p-8 bg-gradient-to-r from-purple-50 to-indigo-50 rounded-2xl">
                <h2 className="text-2xl font-bold text-gray-900 mb-4">
                  Contact Information
                </h2>
                <p className="text-gray-600 mb-4">
                  If you have any questions about these Terms of Service, please
                  contact us:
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
                </div>
              </div>
            </div>

            {/* Agreement Notice */}
            <div className="mt-12 p-6 border-2 border-purple-200 rounded-xl text-center">
              <p className="text-sm text-gray-600">
                By using SmartyCrop, you acknowledge that you have read,
                understood, and agree to be bound by these Terms of Service and
                our Privacy Policy.
              </p>
            </div>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  );
}
