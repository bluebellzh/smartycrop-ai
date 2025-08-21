"use client";

import { useState, useEffect, useCallback } from "react";
import { useRouter } from "next/navigation";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Sparkles, ArrowLeft, Loader2 } from "lucide-react";
import { motion } from "framer-motion";
import { apiClient, type Style, type StyleTemplate } from "@/lib/api";
import { UserMenu } from "@/components/shared/UserMenu";
import { PointsIcon } from "@/components/ui/points-icon";
import { toast } from "@/lib/toast";

interface TemplateWithStyle extends StyleTemplate {
  style_code: string;
  style_name: string;
  style_gradient?: string;
  style_cost: number;
}

// Get template preview image URL
const getTemplatePreviewUrl = (styleCode: string, templateCode: string) => {
  return `/images/templates/${styleCode}/${templateCode}/preview.jpg`;
};

// Default gradient mapping for styles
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

export default function TemplatesPage() {
  const router = useRouter();
  const [templates, setTemplates] = useState<TemplateWithStyle[]>([]);
  const [displayedTemplates, setDisplayedTemplates] = useState<TemplateWithStyle[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isLoadingMore, setIsLoadingMore] = useState(false);
  const [hoveredTemplate, setHoveredTemplate] = useState<string | null>(null);
  
  const INITIAL_LOAD = 9;
  const LOAD_MORE_COUNT = 3;

  useEffect(() => {
    loadTemplates();
  }, []);

  const loadTemplates = async () => {
    try {
      setIsLoading(true);
      const response = await apiClient.getAvailableStyles();
      
      // Flatten all templates from all styles
      const allTemplates: TemplateWithStyle[] = [];
      response.styles.forEach((style: Style) => {
        if (style.templates) {
          style.templates.forEach((template) => {
            allTemplates.push({
              ...template,
              style_code: style.code,
              style_name: style.name,
              style_gradient: style.gradient,
              style_cost: style.generation_cost
            });
          });
        }
      });
      
      // Sort by style display order, then template display order
      allTemplates.sort((a, b) => {
        const styleOrder = response.styles.findIndex((s: Style) => s.code === a.style_code) - 
                          response.styles.findIndex((s: Style) => s.code === b.style_code);
        if (styleOrder !== 0) return styleOrder;
        return a.display_order - b.display_order;
      });
      
      setTemplates(allTemplates);
      setDisplayedTemplates(allTemplates.slice(0, INITIAL_LOAD));
    } catch (error) {
      console.error('Failed to load templates:', error);
      toast.error('Failed to load templates');
    } finally {
      setIsLoading(false);
    }
  };

  const loadMore = useCallback(() => {
    if (isLoadingMore) return;
    
    setIsLoadingMore(true);
    setTimeout(() => {
      const currentCount = displayedTemplates.length;
      const nextTemplates = templates.slice(currentCount, currentCount + LOAD_MORE_COUNT);
      setDisplayedTemplates([...displayedTemplates, ...nextTemplates]);
      setIsLoadingMore(false);
    }, 500); // Simulate loading delay
  }, [displayedTemplates, templates, isLoadingMore]);

  const hasMore = displayedTemplates.length < templates.length;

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
          className="text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700"
        >
          <ArrowLeft className="mr-2 h-4 w-4" />
          Back to Home
        </Button>
      </div>

      {/* Compact Header with How It Works */}
      <div className="bg-gradient-to-r from-purple-600 to-pink-600 text-white py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-8">
            <h1 className="text-4xl font-bold mb-3">Choose Your Art Style</h1>
            <p className="text-lg text-white/90">Transform your photos with AI-powered artistic styles</p>
          </div>
          
          {/* How It Works - Inline */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 max-w-3xl mx-auto">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-white/20 rounded-full flex items-center justify-center flex-shrink-0">
                <span className="text-white font-bold">1</span>
              </div>
              <div className="text-left">
                <p className="text-sm font-semibold">Choose a Template</p>
                <p className="text-xs text-white/80">Pick your favorite style</p>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-white/20 rounded-full flex items-center justify-center flex-shrink-0">
                <span className="text-white font-bold">2</span>
              </div>
              <div className="text-left">
                <p className="text-sm font-semibold">Upload Photo</p>
                <p className="text-xs text-white/80">Any portrait or image</p>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-white/20 rounded-full flex items-center justify-center flex-shrink-0">
                <span className="text-white font-bold">3</span>
              </div>
              <div className="text-left">
                <p className="text-sm font-semibold">Get Artwork</p>
                <p className="text-xs text-white/80">Download your creation</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Templates Grid */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {isLoading ? (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {[...Array(9)].map((_, i) => (
              <div key={i} className="animate-pulse">
                <Card>
                  <div className="aspect-square bg-gray-200 dark:bg-gray-700" />
                  <div className="p-4">
                    <div className="h-5 bg-gray-200 dark:bg-gray-700 rounded mb-2 w-3/4" />
                    <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-1/2" />
                  </div>
                </Card>
              </div>
            ))}
          </div>
        ) : (
          <>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {displayedTemplates.map((template, index) => {
                const templateKey = `${template.style_code}-${template.code}`;
                return (
                  <motion.div
                    key={template.id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.05 * (index % 9), duration: 0.3 }}
                  >
                    <Card
                      className="relative overflow-hidden cursor-pointer transition-all duration-300 hover:scale-105 hover:shadow-xl group"
                      onMouseEnter={() => setHoveredTemplate(templateKey)}
                      onMouseLeave={() => setHoveredTemplate(null)}
                      onClick={() => router.push(`/styles/${template.style_code}/create?template=${template.code}`)}
                    >
                      <CardContent className="p-0">
                        {/* Template Preview Image */}
                        <div className="relative aspect-square bg-gray-100 dark:bg-gray-800 overflow-hidden">
                          <img
                            src={getTemplatePreviewUrl(template.style_code, template.code)}
                            alt={`${template.style_name} - ${template.name}`}
                            className="absolute inset-0 w-full h-full object-cover transition-transform duration-500 group-hover:scale-110"
                            onError={(e) => {
                              const target = e.target as HTMLImageElement;
                              target.style.display = 'none';
                              const fallback = target.nextElementSibling as HTMLElement;
                              if (fallback) fallback.style.display = 'flex';
                            }}
                          />
                          
                          {/* Fallback for missing images */}
                          <div className="absolute inset-0 flex items-center justify-center bg-gradient-to-br from-gray-100 to-gray-200 dark:from-gray-800 dark:to-gray-900" style={{ display: 'none' }}>
                            <Sparkles className="w-12 h-12 text-gray-400" />
                          </div>
                          
                          {/* Style Badge */}
                          <div className="absolute top-3 left-3 z-10">
                            <div className={`bg-gradient-to-r ${getStyleGradient(template.style_code)} text-white px-2.5 py-1 rounded-full text-xs font-bold uppercase tracking-wider shadow-lg`}>
                              {template.style_name}
                            </div>
                          </div>
                          
                          {/* Hover Overlay */}
                          <div className="absolute inset-0 bg-gradient-to-t from-black/70 via-black/20 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                            <div className="absolute bottom-0 left-0 right-0 p-4 text-white">
                              <p className="text-sm font-medium mb-2">Template: {template.name}</p>
                              <Button 
                                size="sm" 
                                className="w-full bg-white/20 backdrop-blur-sm hover:bg-white/30 text-white border border-white/30"
                              >
                                <Sparkles className="w-3 h-3 mr-1.5" />
                                Create with this style
                              </Button>
                            </div>
                          </div>
                        </div>
                        
                        {/* Template Info */}
                        <div className="p-4">
                          <h3 className="font-semibold text-gray-900 dark:text-white mb-1">
                            {template.name}
                          </h3>
                          <div className="flex items-center justify-between">
                            <span className="text-sm text-gray-500 dark:text-gray-400">
                              {template.description || template.style_name}
                            </span>
                            <span className="flex items-center text-sm font-medium text-gray-700 dark:text-gray-300">
                              <PointsIcon className="mr-1 w-3.5 h-3.5 text-purple-600" />
                              {template.style_cost}
                            </span>
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  </motion.div>
                );
              })}
            </div>
            
            {/* Load More Button */}
            {hasMore && (
              <div className="mt-12 text-center">
                <Button
                  onClick={loadMore}
                  disabled={isLoadingMore}
                  variant="outline"
                  size="lg"
                  className="min-w-[200px]"
                >
                  {isLoadingMore ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Loading...
                    </>
                  ) : (
                    <>Load More Templates</>
                  )}
                </Button>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}