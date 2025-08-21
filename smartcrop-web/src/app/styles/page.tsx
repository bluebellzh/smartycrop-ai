"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import Image from "next/image";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Sparkles, Palette, Brush, ArrowLeft } from "lucide-react";
import { motion } from "framer-motion";
import { apiClient, type Style } from "@/lib/api";
import { UserMenu } from "@/components/shared/UserMenu";
import { PointsIcon } from "@/components/ui/points-icon";
import { toast } from "@/lib/toast";

// Sample images for each style (replace with actual images)
const getStyleSampleImage = (code: string) => {
  switch (code) {
    case "one-line":
      // Replace with actual one-line art sample
      return "/images/style-samples/one-line-sample.jpg";
    case "watercolor":
      // Replace with actual watercolor sample
      return "/images/style-samples/watercolor-sample.jpg";
    case "oil-painting":
      // Replace with actual oil painting sample
      return "/images/style-samples/oil-painting-sample.jpg";
    default:
      return "/images/portrait-after.webp";
  }
};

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
    // Redirect to templates page
    router.replace('/templates');
  }, [router]);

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
                    {/* Preview Image - Square aspect ratio for 1024x1024 */}
                    <div className="relative aspect-square bg-gradient-to-br from-gray-100 to-gray-200 dark:from-gray-800 dark:to-gray-900 overflow-hidden group">
                      {/* Sample Image */}
                      <div className="absolute inset-0">
                        <Image
                          src={style.preview_image_url || getStyleSampleImage(style.code)}
                          alt={`${style.name} sample`}
                          fill
                          sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
                          className="object-contain bg-white dark:bg-gray-900 transition-transform duration-700 group-hover:scale-105"
                          quality={90}
                          onError={(e) => {
                            // Fallback to gradient with icon if image fails to load
                            const target = e.target as HTMLImageElement;
                            target.style.display = 'none';
                          }}
                        />
                      </div>
                      
                      {/* Overlay gradient on hover */}
                      <div className={`absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500`} />
                      
                      {/* Style badge */}
                      <div className="absolute top-4 left-4 z-10">
                        <div className={`bg-gradient-to-r ${getStyleGradient(style.code)} text-white px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider shadow-lg`}>
                          {style.name}
                        </div>
                      </div>
                      
                      {/* Floating icon on hover */}
                      <div className="absolute inset-0 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity duration-500">
                        <motion.div
                          initial={{ scale: 0.8, opacity: 0 }}
                          whileHover={{ scale: 1.2 }}
                          animate={hoveredCategory === style.code ? { scale: 1, opacity: 1 } : { scale: 0.8, opacity: 0 }}
                          className="p-4 rounded-full bg-white/90 backdrop-blur-sm shadow-2xl"
                        >
                          <div className={`bg-gradient-to-r ${getStyleGradient(style.code)} bg-clip-text text-transparent`}>
                            {style.icon || getStyleIcon(style.code)}
                          </div>
                        </motion.div>
                      </div>
                      
                      {/* Fallback if no image available */}
                      <div className="absolute inset-0 flex items-center justify-center" style={{ display: 'none' }}>
                        <div 
                          className="p-4 rounded-full text-white"
                          style={{ background: style.gradient || `linear-gradient(135deg, ${getStyleGradient(style.code).replace('from-', '').replace('to-', '').replace(' ', ', ')})` }}
                        >
                          {style.icon || getStyleIcon(style.code)}
                        </div>
                      </div>
                    </div>
                    
                    {/* Style Info */}
                    <div className="p-6 space-y-4">
                      <div>
                        <h3 className="text-2xl font-bold text-gray-900 dark:text-white mb-1">
                          {style.name}
                        </h3>
                        <p className="text-gray-600 dark:text-gray-400 text-sm leading-relaxed">
                          {style.description || "Transform your photos into stunning artwork with AI"}
                        </p>
                      </div>
                      
                      <div className="flex items-center justify-between py-3 border-t border-gray-100 dark:border-gray-800">
                        <div className="flex items-center gap-4">
                          <span className="flex items-center text-sm font-medium text-gray-700 dark:text-gray-300">
                            <PointsIcon className="mr-1.5 w-4 h-4 text-purple-600" />
                            {style.generation_cost} credits
                          </span>
                          {style.templates && style.templates.length > 0 && (
                            <span className="text-sm text-gray-500 dark:text-gray-400">
                              {style.templates.length} styles
                            </span>
                          )}
                        </div>
                      </div>
                      
                      <Button
                        className={`w-full bg-gradient-to-r ${getStyleGradient(style.code)} text-white hover:shadow-lg transform hover:-translate-y-0.5 transition-all duration-200 font-semibold`}
                        size="lg"
                      >
                        <Sparkles className="w-4 h-4 mr-2" />
                        Create Artwork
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