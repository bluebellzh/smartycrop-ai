import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { ClientProviders } from "@/components/providers/ClientProviders";

const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  metadataBase: new URL('https://smartycrop.com'),
  title: {
    default: "SmartyCrop - Professional AI-Powered Image Processing",
    template: "%s | SmartyCrop"
  },
  description: "Professional LinkedIn headshots and real estate agent photo editing. AI-powered image processing and art generation. Remove backgrounds, extract icons, and transform portraits into one-line art, watercolors, and oil paintings.",
  keywords: ['LinkedIn headshot generator', 'real estate photo editing', 'realtor profile pictures', 'real estate agent photos', 'MLS listing photos', 'broker headshots', 'professional business portraits', 'corporate headshots', 'real estate marketing', 'AI background remover', 'icon extractor', 'object segmentation', 'image processing', 'remove background', 'transparent PNG', 'batch processing', 'portrait editor', 'AI art generator', 'one-line art', 'watercolor portrait', 'oil painting generator', 'photo to art', 'portrait transformation'],
  authors: [{ name: 'SmartyCrop Team' }],
  creator: 'SmartyCrop',
  publisher: 'SmartyCrop',
  formatDetection: {
    email: false,
    address: false,
    telephone: false,
  },
  alternates: {
    canonical: 'https://smartycrop.com',
  },
  openGraph: {
    title: 'SmartyCrop - Professional AI-Powered Image Processing',
    description: 'Professional headshots for LinkedIn and real estate agents. Remove backgrounds, extract icons, and segment objects with cutting-edge AI technology.',
    url: 'https://smartycrop.com',
    siteName: 'SmartyCrop',
    locale: 'en_US',
    type: 'website',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'SmartyCrop - Professional AI-Powered Image Processing',
    description: 'Professional headshots for LinkedIn and real estate agents. Remove backgrounds, extract icons, and segment objects with cutting-edge AI technology.',
    creator: '@smartycrop',
    site: '@smartycrop',
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      'max-video-preview': -1,
      'max-image-preview': 'large',
      'max-snippet': -1,
    },
  },
  verification: {
    google: 'your-google-verification-code', // Already verified via other method
    other: {
      'msvalidate.01': 'F52EAA632D4863C3C786E70F10939D13', // Bing verification
    }
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <head>
        <link rel="manifest" href="/manifest.json" />
        <meta name="theme-color" content="#6366F1" />
        {/* Hreflang tags for international SEO */}
        <link rel="alternate" hrefLang="en" href="https://smartycrop.com" />
        <link rel="alternate" hrefLang="x-default" href="https://smartycrop.com" />
      </head>
      <body
        className={`${inter.variable} font-sans antialiased`}
      >
        <ClientProviders>
          {children}
        </ClientProviders>
      </body>
    </html>
  );
}
