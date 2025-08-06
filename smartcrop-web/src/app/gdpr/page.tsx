import { Navigation } from "@/components/marketing/Navigation";
import { Footer } from "@/components/marketing/Footer";
import {
  Shield,
  UserCheck,
  Download,
  Trash2,
  Clock,
  Lock,
  AlertTriangle,
  FileText,
  Globe,
  Users,
} from "lucide-react";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "GDPR Compliance - SmartyCrop",
  description:
    "Learn about your GDPR rights and how SmartyCrop protects your personal data in compliance with data protection regulations.",
};

const gdprRights = [
  {
    id: "access",
    title: "Right to Access",
    icon: UserCheck,
    description: "You have the right to request a copy of your personal data",
    details: [
      "Request what personal data we hold about you",
      "Understand how we process your data",
      "Receive a copy in a structured, commonly used format",
      "Response provided within 30 days of request",
    ],
  },
  {
    id: "rectification",
    title: "Right to Rectification",
    icon: FileText,
    description: "You can request corrections to inaccurate personal data",
    details: [
      "Update incorrect or incomplete information",
      "Add supplementary statements to your data",
      "Request verification of contested data",
      "Corrections made without undue delay",
    ],
  },
  {
    id: "erasure",
    title: "Right to Erasure",
    icon: Trash2,
    description: "You can request deletion of your personal data",
    details: [
      "Request complete deletion of your account",
      "Remove data no longer necessary for processing",
      "Delete data processed unlawfully",
      "Some data may be retained for legal obligations",
    ],
  },
  {
    id: "portability",
    title: "Right to Data Portability",
    icon: Download,
    description: "You can receive your data in a portable format",
    details: [
      "Export your data in machine-readable format",
      "Transfer data directly to another service",
      "Includes data you&apos;ve provided to us",
      "Available for automated processing data only",
    ],
  },
  {
    id: "restriction",
    title: "Right to Restrict Processing",
    icon: Lock,
    description: "You can limit how we use your personal data",
    details: [
      "Temporarily restrict data processing",
      "Contest accuracy while we verify data",
      "Oppose deletion and request restriction instead",
      "Restricted data is stored but not processed",
    ],
  },
  {
    id: "object",
    title: "Right to Object",
    icon: AlertTriangle,
    description: "You can object to certain types of processing",
    details: [
      "Object to direct marketing at any time",
      "Object to processing for legitimate interests",
      "Object to automated decision-making",
      "We must stop unless compelling legitimate grounds exist",
    ],
  },
];

const dataProcessing = [
  {
    title: "Legal Basis for Processing",
    items: [
      {
        basis: "Consent",
        description: "You&apos;ve given clear consent for specific purposes",
      },
      {
        basis: "Contract",
        description: "Processing is necessary to fulfill our service agreement",
      },
      {
        basis: "Legal Obligation",
        description: "We must process data to comply with the law",
      },
      {
        basis: "Legitimate Interests",
        description:
          "Processing is necessary for our legitimate business interests",
      },
    ],
  },
  {
    title: "International Data Transfers",
    items: [
      {
        basis: "Standard Contractual Clauses",
        description:
          "We use EU-approved contracts for transfers outside the EEA",
      },
      {
        basis: "Adequacy Decisions",
        description:
          "Transfers to countries deemed adequate by the EU Commission",
      },
      {
        basis: "Your Consent",
        description: "Explicit consent for specific international transfers",
      },
    ],
  },
];

export default function GDPRPage() {
  return (
    <div className="flex flex-col min-h-screen">
      <Navigation />

      <main className="flex-1 bg-gradient-to-b from-indigo-50 via-white to-purple-50">
        {/* Hero Section */}
        <section className="pt-32 pb-16 px-4 sm:px-6 lg:px-8">
          <div className="max-w-4xl mx-auto">
            <div className="text-center">
              <div className="inline-flex items-center justify-center p-3 bg-gradient-to-r from-indigo-600 to-purple-600 rounded-2xl mb-6">
                <Shield className="h-8 w-8 text-white" />
              </div>
              <h1 className="text-4xl md:text-5xl font-bold text-gray-900 mb-6">
                GDPR Compliance
              </h1>
              <p className="text-xl text-gray-600 mb-4">
                Your rights under the General Data Protection Regulation
              </p>
              <p className="text-sm text-gray-500">
                Effective since: May 25, 2018
              </p>
            </div>
          </div>
        </section>

        {/* Introduction */}
        <section className="px-4 sm:px-6 lg:px-8 pb-12">
          <div className="max-w-4xl mx-auto">
            <div className="prose prose-lg max-w-none">
              <p className="text-gray-600 leading-relaxed">
                SmartyCrop is committed to protecting your personal data and
                respecting your privacy rights under the General Data Protection
                Regulation (GDPR). This page explains your rights as a data
                subject and how we ensure compliance with GDPR requirements when
                processing personal data of individuals in the European Economic
                Area (EEA) and United Kingdom.
              </p>
            </div>
          </div>
        </section>

        {/* Your GDPR Rights */}
        <section className="px-4 sm:px-6 lg:px-8 pb-16">
          <div className="max-w-4xl mx-auto">
            <div className="mb-12">
              <h2 className="text-3xl font-bold text-gray-900 mb-4 text-center">
                Your GDPR Rights
              </h2>
              <p className="text-gray-600 text-center max-w-2xl mx-auto">
                Under GDPR, you have specific rights regarding your personal
                data. We&apos;re committed to facilitating the exercise of these
                rights.
              </p>
            </div>

            <div className="grid gap-6 md:grid-cols-2">
              {gdprRights.map((right, index) => (
                <div
                  key={right.id}
                  className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6"
                >
                  <div className="flex items-start gap-4 mb-4">
                    <div className="p-2 bg-gradient-to-r from-indigo-600 to-purple-600 rounded-lg flex-shrink-0">
                      <right.icon className="h-6 w-6 text-white" />
                    </div>
                    <div>
                      <h3 className="text-xl font-bold text-gray-900 mb-2">
                        {right.title}
                      </h3>
                      <p className="text-gray-600 mb-4">{right.description}</p>
                      <ul className="space-y-2">
                        {right.details.map((detail, detailIndex) => (
                          <li
                            key={detailIndex}
                            className="flex items-start gap-2"
                          >
                            <span className="text-purple-600 mt-1">•</span>
                            <span className="text-sm text-gray-600">
                              {detail}
                            </span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Data Processing Information */}
        <section className="px-4 sm:px-6 lg:px-8 pb-16">
          <div className="max-w-4xl mx-auto">
            {dataProcessing.map((section, sectionIndex) => (
              <div key={sectionIndex} className="mb-12">
                <h2 className="text-2xl font-bold text-gray-900 mb-6">
                  {section.title}
                </h2>
                <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-8">
                  <div className="space-y-4">
                    {section.items.map((item, itemIndex) => (
                      <div
                        key={itemIndex}
                        className="flex items-start gap-4 pb-4 border-b border-gray-100 last:border-0 last:pb-0"
                      >
                        <div className="flex-shrink-0">
                          <div className="w-2 h-2 bg-purple-600 rounded-full mt-2"></div>
                        </div>
                        <div>
                          <h4 className="font-semibold text-gray-900 mb-1">
                            {item.basis}
                          </h4>
                          <p className="text-gray-600">{item.description}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Data Protection Measures */}
        <section className="px-4 sm:px-6 lg:px-8 pb-16">
          <div className="max-w-4xl mx-auto">
            <div className="bg-gradient-to-r from-indigo-50 to-purple-50 rounded-2xl p-8">
              <div className="flex items-start gap-4 mb-6">
                <div className="p-2 bg-gradient-to-r from-indigo-600 to-purple-600 rounded-lg flex-shrink-0">
                  <Lock className="h-6 w-6 text-white" />
                </div>
                <h2 className="text-2xl font-bold text-gray-900">
                  Data Protection Measures
                </h2>
              </div>

              <div className="grid md:grid-cols-2 gap-6 ml-14">
                <div>
                  <h3 className="font-semibold text-gray-900 mb-3">
                    Technical Measures
                  </h3>
                  <ul className="space-y-2">
                    <li className="flex items-start gap-2">
                      <span className="text-purple-600 mt-1">•</span>
                      <span className="text-gray-600">
                        End-to-end encryption for data transfers
                      </span>
                    </li>
                    <li className="flex items-start gap-2">
                      <span className="text-purple-600 mt-1">•</span>
                      <span className="text-gray-600">
                        Regular security audits and penetration testing
                      </span>
                    </li>
                    <li className="flex items-start gap-2">
                      <span className="text-purple-600 mt-1">•</span>
                      <span className="text-gray-600">
                        Access logging and monitoring
                      </span>
                    </li>
                  </ul>
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900 mb-3">
                    Organizational Measures
                  </h3>
                  <ul className="space-y-2">
                    <li className="flex items-start gap-2">
                      <span className="text-purple-600 mt-1">•</span>
                      <span className="text-gray-600">
                        Privacy by design and default
                      </span>
                    </li>
                    <li className="flex items-start gap-2">
                      <span className="text-purple-600 mt-1">•</span>
                      <span className="text-gray-600">
                        Regular staff training on data protection
                      </span>
                    </li>
                    <li className="flex items-start gap-2">
                      <span className="text-purple-600 mt-1">•</span>
                      <span className="text-gray-600">
                        Data Protection Impact Assessments (DPIAs)
                      </span>
                    </li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* How to Exercise Your Rights */}
        <section className="px-4 sm:px-6 lg:px-8 pb-20">
          <div className="max-w-4xl mx-auto">
            <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-8">
              <div className="flex items-start gap-4 mb-6">
                <div className="p-2 bg-gradient-to-r from-indigo-600 to-purple-600 rounded-lg flex-shrink-0">
                  <Users className="h-6 w-6 text-white" />
                </div>
                <h2 className="text-2xl font-bold text-gray-900">
                  How to Exercise Your Rights
                </h2>
              </div>

              <div className="ml-14 space-y-6">
                <div>
                  <h3 className="font-semibold text-gray-900 mb-3">
                    Submit a Request
                  </h3>
                  <p className="text-gray-600 mb-4">
                    To exercise any of your GDPR rights, please contact our Data
                    Protection Officer:
                  </p>
                  <div className="bg-gray-50 rounded-lg p-4 space-y-2">
                    <p className="text-gray-700">
                      <span className="font-semibold">Email:</span>{" "}
                      <a
                        href="mailto:dpo@smartycrop.com"
                        className="text-purple-600 hover:text-purple-700"
                      >
                        dpo@smartycrop.com
                      </a>
                    </p>
                  </div>
                </div>

                <div>
                  <h3 className="font-semibold text-gray-900 mb-3">
                    What to Include
                  </h3>
                  <ul className="space-y-2">
                    <li className="flex items-start gap-2">
                      <span className="text-purple-600 mt-1">•</span>
                      <span className="text-gray-600">
                        Your full name and account email
                      </span>
                    </li>
                    <li className="flex items-start gap-2">
                      <span className="text-purple-600 mt-1">•</span>
                      <span className="text-gray-600">
                        Specific right(s) you wish to exercise
                      </span>
                    </li>
                    <li className="flex items-start gap-2">
                      <span className="text-purple-600 mt-1">•</span>
                      <span className="text-gray-600">
                        Any relevant details about your request
                      </span>
                    </li>
                    <li className="flex items-start gap-2">
                      <span className="text-purple-600 mt-1">•</span>
                      <span className="text-gray-600">
                        Proof of identity (we may request this for security)
                      </span>
                    </li>
                  </ul>
                </div>

                <div className="bg-purple-50 rounded-lg p-4">
                  <p className="text-sm text-gray-700">
                    <span className="font-semibold">Response Time:</span> We
                    will respond to your request within 30 days. In complex
                    cases, we may extend this by an additional 60 days, but
                    we&apos;ll inform you of any delays and the reasons.
                  </p>
                </div>
              </div>
            </div>

            {/* Supervisory Authority */}
            <div className="mt-8 p-6 bg-gradient-to-r from-purple-50 to-indigo-50 rounded-2xl">
              <div className="flex items-start gap-4">
                <div className="p-2 bg-gradient-to-r from-indigo-600 to-purple-600 rounded-lg flex-shrink-0">
                  <Globe className="h-6 w-6 text-white" />
                </div>
                <div>
                  <h3 className="text-xl font-bold text-gray-900 mb-3">
                    Right to Lodge a Complaint
                  </h3>
                  <p className="text-gray-600">
                    If you&apos;re not satisfied with how we handle your request, you
                    have the right to lodge a complaint with your local
                    supervisory authority. You can find your local authority at{" "}
                    <a
                      href="https://edpb.europa.eu/about-edpb/board/members_en"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-purple-600 hover:text-purple-700"
                    >
                      edpb.europa.eu
                    </a>
                  </p>
                </div>
              </div>
            </div>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  );
}
