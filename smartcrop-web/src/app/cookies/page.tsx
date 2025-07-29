import { Navigation } from "@/components/marketing/Navigation";
import { Footer } from "@/components/marketing/Footer";
import {
  Cookie,
  Info,
  Settings,
  Shield,
  BarChart3,
  Zap,
  Monitor,
  FileQuestion,
} from "lucide-react";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "Cookie Policy - SmartyCrop",
  description:
    "Learn about how SmartyCrop uses cookies to improve your experience and provide personalized features.",
};

const cookieTypes = [
  {
    id: "essential",
    title: "Essential Cookies",
    icon: Zap,
    alwaysEnabled: true,
    description: "Required for the website to function properly",
    cookies: [
      {
        name: "session_id",
        purpose: "Maintains user session state",
        duration: "Session",
      },
      {
        name: "auth_token",
        purpose: "Authentication and security",
        duration: "7 days",
      },
      {
        name: "csrf_token",
        purpose: "Protects against cross-site request forgery",
        duration: "Session",
      },
    ],
  },
  {
    id: "functional",
    title: "Functional Cookies",
    icon: Settings,
    description: "Enable personalized features and preferences",
    cookies: [
      {
        name: "user_preferences",
        purpose: "Stores user interface preferences",
        duration: "1 year",
      },
      {
        name: "language",
        purpose: "Remembers language selection",
        duration: "1 year",
      },
      {
        name: "theme",
        purpose: "Stores light/dark mode preference",
        duration: "1 year",
      },
    ],
  },
  {
    id: "analytics",
    title: "Analytics Cookies",
    icon: BarChart3,
    description: "Help us understand how visitors use our website",
    cookies: [
      {
        name: "_ga",
        purpose: "Google Analytics tracking",
        duration: "2 years",
      },
      {
        name: "_gid",
        purpose: "Google Analytics session tracking",
        duration: "24 hours",
      },
      {
        name: "mixpanel_id",
        purpose: "Product analytics and user behavior",
        duration: "1 year",
      },
    ],
  },
  {
    id: "marketing",
    title: "Marketing Cookies",
    icon: Monitor,
    description: "Used to deliver relevant advertisements",
    cookies: [
      {
        name: "fbp",
        purpose: "Facebook advertising",
        duration: "3 months",
      },
      {
        name: "google_ads",
        purpose: "Google advertising optimization",
        duration: "90 days",
      },
    ],
  },
];

const sections = [
  {
    id: "what-are-cookies",
    title: "What Are Cookies?",
    icon: Info,
    content: `Cookies are small text files that are placed on your device when you visit a website. They help the website remember information about your visit, which can make your next visit easier and the site more useful to you. SmartyCrop uses cookies and similar technologies to provide, protect, and improve our services.`,
  },
  {
    id: "how-we-use",
    title: "How We Use Cookies",
    icon: Cookie,
    content: `We use cookies to remember your preferences, understand how you use our service, measure the effectiveness of our marketing campaigns, and improve your overall experience. Some cookies are essential for the operation of our website, while others help us enhance performance and functionality.`,
  },
  {
    id: "your-choices",
    title: "Your Cookie Choices",
    icon: Shield,
    content: `You have control over the cookies we use. You can manage your cookie preferences through our cookie banner when you first visit our site, or at any time through your browser settings. Please note that disabling certain cookies may limit your ability to use some features of our service.`,
  },
];

export default function CookiesPage() {
  return (
    <div className="flex flex-col min-h-screen">
      <Navigation />

      <main className="flex-1 bg-gradient-to-b from-indigo-50 via-white to-purple-50">
        {/* Hero Section */}
        <section className="pt-32 pb-16 px-4 sm:px-6 lg:px-8">
          <div className="max-w-4xl mx-auto">
            <div className="text-center">
              <div className="inline-flex items-center justify-center p-3 bg-gradient-to-r from-indigo-600 to-purple-600 rounded-2xl mb-6">
                <Cookie className="h-8 w-8 text-white" />
              </div>
              <h1 className="text-4xl md:text-5xl font-bold text-gray-900 mb-6">
                Cookie Policy
              </h1>
              <p className="text-xl text-gray-600 mb-4">
                Understanding how we use cookies to improve your experience
              </p>
              <p className="text-sm text-gray-500">
                Last updated:{" "}
                {new Date().toLocaleDateString("en-US", {
                  month: "long",
                  day: "numeric",
                  year: "numeric",
                })}
              </p>
            </div>
          </div>
        </section>

        {/* Introduction Sections */}
        <section className="px-4 sm:px-6 lg:px-8 pb-12">
          <div className="max-w-4xl mx-auto">
            {sections.map((section, index) => (
              <div key={section.id} className="mb-10">
                <div className="flex items-start gap-4 mb-4">
                  <div className="p-2 bg-gradient-to-r from-indigo-600 to-purple-600 rounded-lg flex-shrink-0">
                    <section.icon className="h-6 w-6 text-white" />
                  </div>
                  <div>
                    <h2 className="text-2xl font-bold text-gray-900 mb-3">
                      {section.title}
                    </h2>
                    <p className="text-gray-600 leading-relaxed">
                      {section.content}
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Cookie Types */}
        <section className="px-4 sm:px-6 lg:px-8 pb-20">
          <div className="max-w-4xl mx-auto">
            <div className="mb-12">
              <h2 className="text-3xl font-bold text-gray-900 mb-4 text-center">
                Types of Cookies We Use
              </h2>
              <p className="text-gray-600 text-center max-w-2xl mx-auto">
                We use different types of cookies to optimize your experience.
                Here's a detailed breakdown:
              </p>
            </div>

            <div className="space-y-6">
              {cookieTypes.map((type, index) => (
                <div
                  key={type.id}
                  className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden"
                >
                  <div className="p-6">
                    <div className="flex items-start justify-between mb-4">
                      <div className="flex items-start gap-4">
                        <div className="p-2 bg-gradient-to-r from-indigo-600 to-purple-600 rounded-lg flex-shrink-0">
                          <type.icon className="h-5 w-5 text-white" />
                        </div>
                        <div>
                          <h3 className="text-xl font-bold text-gray-900">
                            {type.title}
                          </h3>
                          <p className="text-gray-600 mt-1">
                            {type.description}
                          </p>
                        </div>
                      </div>
                      {type.alwaysEnabled && (
                        <span className="px-3 py-1 bg-green-100 text-green-700 text-sm font-medium rounded-full">
                          Always Active
                        </span>
                      )}
                    </div>

                    <div className="ml-14">
                      <table className="w-full">
                        <thead>
                          <tr className="text-left text-sm font-medium text-gray-500 border-b">
                            <th className="pb-2 pr-4">Cookie Name</th>
                            <th className="pb-2 pr-4">Purpose</th>
                            <th className="pb-2">Duration</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-gray-100">
                          {type.cookies.map((cookie, cookieIndex) => (
                            <tr key={cookieIndex}>
                              <td className="py-3 pr-4 text-sm font-mono text-gray-700">
                                {cookie.name}
                              </td>
                              <td className="py-3 pr-4 text-sm text-gray-600">
                                {cookie.purpose}
                              </td>
                              <td className="py-3 text-sm text-gray-600">
                                {cookie.duration}
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {/* Managing Cookies */}
            <div className="mt-16 p-8 bg-gradient-to-r from-indigo-50 to-purple-50 rounded-2xl">
              <div className="flex items-start gap-4">
                <div className="p-2 bg-gradient-to-r from-indigo-600 to-purple-600 rounded-lg flex-shrink-0">
                  <Settings className="h-6 w-6 text-white" />
                </div>
                <div>
                  <h2 className="text-2xl font-bold text-gray-900 mb-4">
                    How to Manage Cookies
                  </h2>
                  <div className="space-y-4 text-gray-600">
                    <p>
                      Most web browsers allow you to control cookies through
                      their settings preferences. However, limiting cookies may
                      impact your experience of our site.
                    </p>
                    <div>
                      <p className="font-semibold mb-2">
                        Browser Cookie Settings:
                      </p>
                      <ul className="space-y-1 ml-4">
                        <li className="flex items-start gap-2">
                          <span className="text-purple-600 mt-1">•</span>
                          <span>
                            Chrome: Settings → Privacy and security → Cookies
                          </span>
                        </li>
                        <li className="flex items-start gap-2">
                          <span className="text-purple-600 mt-1">•</span>
                          <span>
                            Firefox: Settings → Privacy & Security → Cookies
                          </span>
                        </li>
                        <li className="flex items-start gap-2">
                          <span className="text-purple-600 mt-1">•</span>
                          <span>Safari: Preferences → Privacy → Cookies</span>
                        </li>
                        <li className="flex items-start gap-2">
                          <span className="text-purple-600 mt-1">•</span>
                          <span>
                            Edge: Settings → Privacy, search, and services →
                            Cookies
                          </span>
                        </li>
                      </ul>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Contact Section */}
            <div className="mt-8 text-center">
              <div className="inline-flex items-center gap-2 text-sm text-gray-500">
                <FileQuestion className="h-4 w-4" />
                <span>
                  Questions about our use of cookies? Contact us at{" "}
                  <a
                    href="mailto:privacy@smartycrop.com"
                    className="text-purple-600 hover:text-purple-700"
                  >
                    privacy@smartycrop.com
                  </a>
                </span>
              </div>
            </div>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  );
}
