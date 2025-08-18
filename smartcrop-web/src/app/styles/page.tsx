"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Sparkles, Palette, Brush, ArrowLeft } from "lucide-react";
import { motion } from "framer-motion";
import { apiClient, type Style } from "@/lib/api";
import { UserMenu } from "@/components/shared/UserMenu";
import { PointsIcon } from "@/components/ui/points-icon";
import { toast } from "@/lib/toast";

// Default icon mapping for styles
const getStyleIcon = (code: string) => {
  switch (code) {
    case "one-line":
      return <Brush className="w-8 h-8" />;
    case "watercolor":
      return <Palette className="w-8 h-8" />;
    case "oil-painting":
      return <Sparkles className="w-8 h-8" />;
    default:
      return <Palette className="w-8 h-8" />;
  }
};

// Default gradient mapping
const getStyleGradient = (code: string) => {
  switch (code) {
    case "one-line":
      return "from-purple-600 to-pink-600";
    case "watercolor":
      return "from-cyan-500 to-blue-600";
    case "oil-painting":
      return "from-amber-500 to-orange-600";
    default:
      return "from-indigo-600 to-purple-600";
  }
};

export default function StylesPage() {
  const router = useRouter();
  const [hoveredCategory, setHoveredCategory] = useState<string | null>(null);
  const [styles, setStyles] = useState<Style[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadStyles();
  }, []);

  const loadStyles = async () => {
    try {
      setIsLoading(true);
      const response = await apiClient.getAvailableStyles();
      setStyles(response.styles);
    } catch (error) {
      console.error('Failed to load styles:', error);
      toast.error('Failed to load styles');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800">
      {/* Fixed Top Right Avatar */}
      <div className="fixed top-6 right-6 z-50">
        <UserMenu />
      </div>

      {/* Back Button */}
      <div className="absolute top-6 left-6 z-40">
        <Button
          variant="ghost"
          onClick={() => router.push('/')}
          className="text-white hover:bg-white/20"
        >
          <ArrowLeft className="mr-2 h-4 w-4" />
          Back to Home
        </Button>
      </div>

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
              AI Portrait Art Generator - Transform Photos into Art
            </h1>
            <p className="text-xl mb-8 text-white/90">
              Convert portraits into stunning one-line art, watercolor paintings, and oil masterpieces with advanced AI
            </p>
            <div className="inline-flex items-center gap-2 bg-white/20 backdrop-blur-sm px-6 py-3 rounded-full">
              <Sparkles className="w-5 h-5" />
              <span className="font-semibold flex items-center">
                2 <PointsIcon className="ml-1 mr-2 w-4 h-4" /> per style transformation
              </span>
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
          
          {isLoading ? (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
              {[1, 2, 3].map((i) => (
                <div key={i} className="animate-pulse">
                  <Card>
                    <div className="h-64 bg-gray-200 dark:bg-gray-700" />
                    <div className="p-6">
                      <div className="h-6 bg-gray-200 dark:bg-gray-700 rounded mb-2" />
                      <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded mb-4" />
                      <div className="h-10 bg-gray-200 dark:bg-gray-700 rounded" />
                    </div>
                  </Card>
                </div>
              ))}
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
              {styles.map((style, index) => (
              <motion.div
                key={style.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 * index, duration: 0.5 }}
              >
                <Card
                  className="relative overflow-hidden cursor-pointer transition-all duration-300 hover:scale-105 hover:shadow-2xl"
                  onMouseEnter={() => setHoveredCategory(style.code)}
                  onMouseLeave={() => setHoveredCategory(null)}
                  onClick={() => router.push(`/styles/${style.code}/create`)}
                >
                  <div className={`absolute inset-0 bg-gradient-to-br ${getStyleGradient(style.code)} opacity-0 transition-opacity duration-300 ${
                    hoveredCategory === style.code ? "opacity-10" : ""
                  }`} />
                  
                  <CardContent className="p-0">
                    {/* Preview Image */}
                    <div className="relative h-64 bg-gray-200 dark:bg-gray-700 overflow-hidden">
                      <div className="absolute inset-0 flex items-center justify-center">
                        <div 
                          className="p-4 rounded-full text-white"
                          style={{ background: style.gradient || `linear-gradient(135deg, ${getStyleGradient(style.code).replace('from-', '').replace('to-', '').replace(' ', ', ')})` }}
                        >
                          {style.icon || getStyleIcon(style.code)}
                        </div>
                      </div>
                    </div>
                    
                    {/* Style Info */}
                    <div className="p-6">
                      <h3 className="text-xl font-bold mb-2 text-gray-900 dark:text-white">
                        {style.name.toUpperCase()}
                      </h3>
                      <p className="text-gray-600 dark:text-gray-400 mb-4">
                        {style.description || "Transform your photos with AI"}
                      </p>
                      
                      <div className="flex items-center justify-between mb-4">
                        <span className="text-sm text-gray-500 flex items-center">
                          {style.generation_cost} <PointsIcon className="ml-1 w-4 h-4" /> per image
                        </span>
                        {style.templates && (
                          <span className="text-sm text-gray-500">
                            {style.templates.length} templates
                          </span>
                        )}
                      </div>
                      
                      <Button
                        className={`w-full bg-gradient-to-r ${getStyleGradient(style.code)} text-white hover:opacity-90 transition-opacity`}
                      >
                        <Sparkles className="w-4 h-4 mr-2" />
                        Select Style
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            ))}
          </div>
          )}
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