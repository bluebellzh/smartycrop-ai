'use client'

import { Github, Twitter, Mail } from "lucide-react"
import { motion } from "framer-motion"
import { SmartyCropLogo } from "@/components/shared/SmartyCropLogo"

const footerSections = [
  {
    title: "Background Removal",
    links: [
      { name: "AI Background Removal", href: "/ai-background-removal" },
      { name: "Headshot Background", href: "/headshot-background-removal" },
      { name: "Icon Background", href: "/icon-background-removal" },
      { name: "Portrait Background", href: "/portrait-background-removal" },
      { name: "Batch Processing", href: "/batch-background-removal" },
      { name: "Free Tool", href: "/free-background-remover" },
    ]
  },
  {
    title: "Professional Photos",
    links: [
      { name: "LinkedIn Headshots", href: "/headshot-background-removal" },
      { name: "Real Estate Photos", href: "/real-estate-photo-editing" },
      { name: "Professional Headshots", href: "/styles/professional" },
      { name: "Business Portraits", href: "/styles/professional/create" },
      { name: "E-commerce Photos", href: "/ecommerce-background-removal" },
      { name: "Photo Background Changer", href: "/photo-background-changer" },
    ]
  },
  {
    title: "AI Art Styles",
    links: [
      { name: "One-Line Art", href: "/one-line-art-generator" },
      { name: "Watercolor Portraits", href: "/watercolor-portrait-generator" },
      { name: "Oil Paintings", href: "/oil-painting-generator" },
      { name: "All Templates", href: "/templates" },
      { name: "Custom Portraits", href: "/couple-portrait-from-photo" },
      { name: "Pet Memorials", href: "/pet-memorial-portrait" },
    ]
  },
  {
    title: "Company",
    links: [
      { name: "About Us", href: "/about" },
      { name: "Pricing", href: "/pricing" },
      { name: "Blog", href: "/blog" },
      { name: "Contact", href: "/contact" },
      { name: "API Docs", href: "/docs/api" },
      { name: "Help Center", href: "/help" },
    ]
  },
  {
    title: "Legal",
    links: [
      { name: "Privacy Policy", href: "/privacy" },
      { name: "Terms of Service", href: "/terms" },
      { name: "Cookie Policy", href: "/cookies" },
      { name: "GDPR", href: "/gdpr" },
    ]
  }
]

const socialLinks = [
  { name: "Twitter", href: "#", icon: Twitter },
  { name: "GitHub", href: "#", icon: Github },
  { name: "Email", href: "mailto:hello@smartycrop.com", icon: Mail },
]

export function Footer() {
  return (
    <footer className="bg-gray-900 text-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-8">
          {/* Brand */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            viewport={{ once: true }}
            className="col-span-2 lg:col-span-1"
          >
            <div className="flex items-center gap-2 mb-6">
              <SmartyCropLogo size={20} />
              <span className="text-xl font-bold">SmartyCrop</span>
            </div>
            <p className="text-gray-400 mb-6 max-w-sm">
              Professional AI-powered image processing. Remove backgrounds, extract icons, 
              and segment objects with cutting-edge technology.
            </p>
            <div className="flex space-x-4">
              {socialLinks.map((social) => (
                <motion.a
                  key={social.name}
                  href={social.href}
                  whileHover={{ scale: 1.1 }}
                  whileTap={{ scale: 0.9 }}
                  className="p-2 bg-gray-800 rounded-lg hover:bg-gray-700 transition-colors duration-200"
                >
                  <social.icon className="h-5 w-5" />
                  <span className="sr-only">{social.name}</span>
                </motion.a>
              ))}
            </div>
          </motion.div>

          {/* Footer sections */}
          {footerSections.map((section, index) => (
            <motion.div
              key={section.title}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: index * 0.1 }}
              viewport={{ once: true }}
              className="col-span-1"
            >
              <h3 className="text-sm font-semibold text-gray-300 uppercase tracking-wider mb-4">
                {section.title}
              </h3>
              <ul className="space-y-3">
                {section.links.map((link) => (
                  <li key={link.name}>
                    <a
                      href={link.href}
                      className="text-gray-400 hover:text-white transition-colors duration-200"
                    >
                      {link.name}
                    </a>
                  </li>
                ))}
              </ul>
            </motion.div>
          ))}
        </div>

        {/* Bottom section */}
        <motion.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          viewport={{ once: true }}
          className="border-t border-gray-800 mt-12 pt-8 flex flex-col md:flex-row justify-between items-center"
        >
          <p className="text-gray-400 text-sm">
            © 2025 SmartyCrop. All rights reserved.
          </p>
          <div className="flex items-center gap-6 mt-4 md:mt-0">
            <div className="flex items-center gap-2 text-sm text-gray-400">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
              <span>All systems operational</span>
            </div>
            <div className="text-sm text-gray-400">
              Made with ❤️ for creators
            </div>
          </div>
        </motion.div>
      </div>
    </footer>
  )
}