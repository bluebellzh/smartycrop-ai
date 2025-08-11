"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Sparkles, Palette, Brush } from "lucide-react";
import Image from "next/image";
import { motion } from "framer-motion";

interface StyleCategory {
  id: string;
  name: string;
  description: string;
  icon: React.ReactNode;
  previewImage: string;
  gradient: string;
}

const styleCategories: StyleCategory[] = [
  {
    id: "one-line",
    name: "ONE-LINE DRAWING",
    description: "Minimalist continuous line art",
    icon: <Brush className="w-8 h-8" />,
    previewImage: "/styles/one-line-preview.jpg",
    gradient: "from-purple-600 to-pink-600",
  },
  {
    id: "watercolor",
    name: "WATERCOLOR PAINTING",
    description: "Soft, artistic watercolor effects",
    icon: <Palette className="w-8 h-8" />,
    previewImage: "/styles/watercolor-preview.jpg",
    gradient: "from-cyan-500 to-blue-600",
  },
  {
    id: "oil-painting",
    name: "OIL PAINTING",
    description: "Classic oil painting textures",
    icon: <Sparkles className="w-8 h-8" />,
    previewImage: "/styles/oil-preview.jpg",
    gradient: "from-amber-500 to-orange-600",
  },
];

export default function StylesPage() {
  const router = useRouter();
  const [hoveredCategory, setHoveredCategory] = useState<string | null>(null);

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800">
      {/* Hero Section */}
      <div className="relative overflow-hidden bg-gradient-to-r from-purple-600 to-pink-600 text-white">
        <div className="absolute inset-0 bg-black/20" />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="text-center"
          >
            <h1 className="text-5xl font-bold mb-6">
              Transform Your Photos with AI Styles
            </h1>
            <p className="text-xl mb-8 text-white/90">
              Turn your photos into stunning artistic masterpieces with our AI-powered style transformations
            </p>
            <div className="inline-flex items-center gap-2 bg-white/20 backdrop-blur-sm px-6 py-3 rounded-full">
              <Sparkles className="w-5 h-5" />
              <span className="font-semibold">2 points per style transformation</span>
            </div>
          </motion.div>
        </div>
      </div>

      {/* Style Categories Grid */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2, duration: 0.6 }}
        >
          <h2 className="text-3xl font-bold text-center mb-12 text-gray-900 dark:text-white">
            Choose Your Style
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {styleCategories.map((category, index) => (
              <motion.div
                key={category.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 * index, duration: 0.5 }}
              >
                <Card
                  className="relative overflow-hidden cursor-pointer transition-all duration-300 hover:scale-105 hover:shadow-2xl"
                  onMouseEnter={() => setHoveredCategory(category.id)}
                  onMouseLeave={() => setHoveredCategory(null)}
                  onClick={() => router.push(`/styles/${category.id}/create`)}
                >
                  <div className={`absolute inset-0 bg-gradient-to-br ${category.gradient} opacity-0 transition-opacity duration-300 ${
                    hoveredCategory === category.id ? "opacity-10" : ""
                  }`} />
                  
                  <CardContent className="p-0">
                    {/* Preview Image */}
                    <div className="relative h-64 bg-gray-200 dark:bg-gray-700 overflow-hidden">
                      <div className="absolute inset-0 flex items-center justify-center">
                        <div className={`p-4 rounded-full bg-gradient-to-br ${category.gradient} text-white`}>
                          {category.icon}
                        </div>
                      </div>
                      {/* Add actual preview images when available */}
                      {/*<Image
                        src={category.previewImage}
                        alt={category.name}
                        fill
                        className="object-cover"
                      />*/}
                    </div>
                    
                    {/* Category Info */}
                    <div className="p-6">
                      <h3 className="text-xl font-bold mb-2 text-gray-900 dark:text-white">
                        {category.name}
                      </h3>
                      <p className="text-gray-600 dark:text-gray-400 mb-4">
                        {category.description}
                      </p>
                      
                      <Button
                        className={`w-full bg-gradient-to-r ${category.gradient} text-white hover:opacity-90 transition-opacity`}
                      >
                        <Sparkles className="w-4 h-4 mr-2" />
                        Explore Templates
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            ))}
          </div>
        </motion.div>

        {/* Info Section */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5, duration: 0.6 }}
          className="mt-16 text-center"
        >
          <div className="bg-white dark:bg-gray-800 rounded-2xl p-8 shadow-lg">
            <h3 className="text-2xl font-bold mb-4 text-gray-900 dark:text-white">
              How It Works
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-8">
              <div className="text-center">
                <div className="w-12 h-12 mx-auto mb-4 bg-purple-100 dark:bg-purple-900 rounded-full flex items-center justify-center">
                  <span className="text-purple-600 dark:text-purple-400 font-bold">1</span>
                </div>
                <h4 className="font-semibold mb-2 text-gray-900 dark:text-white">Choose a Style</h4>
                <p className="text-gray-600 dark:text-gray-400">
                  Select from our artistic style categories
                </p>
              </div>
              <div className="text-center">
                <div className="w-12 h-12 mx-auto mb-4 bg-purple-100 dark:bg-purple-900 rounded-full flex items-center justify-center">
                  <span className="text-purple-600 dark:text-purple-400 font-bold">2</span>
                </div>
                <h4 className="font-semibold mb-2 text-gray-900 dark:text-white">Upload Your Photo</h4>
                <p className="text-gray-600 dark:text-gray-400">
                  Works with portraits, pets, and any photo
                </p>
              </div>
              <div className="text-center">
                <div className="w-12 h-12 mx-auto mb-4 bg-purple-100 dark:bg-purple-900 rounded-full flex items-center justify-center">
                  <span className="text-purple-600 dark:text-purple-400 font-bold">3</span>
                </div>
                <h4 className="font-semibold mb-2 text-gray-900 dark:text-white">Get Your Artwork</h4>
                <p className="text-gray-600 dark:text-gray-400">
                  Download your AI-transformed masterpiece
                </p>
              </div>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
}