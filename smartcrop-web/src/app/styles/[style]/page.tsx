"use client";

import { useState, useCallback, useEffect } from "react";
import { useRouter, useParams } from "next/navigation";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { ChevronLeft, Sparkles, Check, Loader2 } from "lucide-react";
import { motion } from "framer-motion";
import { apiClient, type Style, type StyleTemplate } from "@/lib/api";
import { toast } from "@/lib/toast";
import { UserMenu } from "@/components/shared/UserMenu";
import { PointsIcon } from "@/components/ui/points-icon";
import { Breadcrumbs } from "@/components/seo/Breadcrumbs";

export default function StyleCategoryPage() {
  const router = useRouter();
  const params = useParams();
  const styleCode = params.style as string;
  
  const [currentStyle, setCurrentStyle] = useState<Style | null>(null);
  const [selectedTemplate, setSelectedTemplate] = useState<StyleTemplate | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const loadStyleData = useCallback(async () => {
    try {
      setIsLoading(true);
      const response = await apiClient.getAvailableStyles();
      
      const foundStyle = response.styles.find(s => s.code === styleCode);
      if (!foundStyle) {
        toast.error('Style not found');
        router.push('/styles');
        return;
      }
      
      setCurrentStyle(foundStyle);
      
      // Use local template images
      if (foundStyle.templates && foundStyle.templates.length > 0) {
        foundStyle.templates = foundStyle.templates.map(t => ({
          ...t,
          preview_image_url: `/images/templates/${styleCode}/${t.code}/preview.webp`,
          thumbnail_image_url: `/images/templates/${styleCode}/${t.code}/thumbnail.webp`
        }));
      }
    } catch (error) {
      console.error('Failed to load style data:', error);
      toast.error('Failed to load style data');
    } finally {
      setIsLoading(false);
    }
  }, [styleCode, router]);

  useEffect(() => {
    loadStyleData();
  }, [loadStyleData]);

  const handleTemplateSelect = (template: StyleTemplate) => {
    setSelectedTemplate(template);
    // Navigate to create page with selected template
    router.push(`/styles/${styleCode}/create?template=${template.code}`);
  };

  // Get gradient for style
  const getGradient = () => {
    if (currentStyle?.gradient) return currentStyle.gradient;
    switch (styleCode) {
      case "one-line": return "from-purple-600 to-pink-600";
      case "watercolor": return "from-cyan-500 to-blue-600";
      case "oil-painting": return "from-amber-500 to-orange-600";
      default: return "from-gray-600 to-gray-700";
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800 flex items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-indigo-600" />
      </div>
    );
  }

  if (!currentStyle) {
    return null;
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800">
      {/* Breadcrumbs */}
      <div className="bg-white dark:bg-gray-900 border-b border-gray-200 dark:border-gray-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3">
          <Breadcrumbs 
            items={[
              { name: 'Styles', url: '/styles' },
              { name: currentStyle.name }
            ]}
          />
        </div>
      </div>
      
      {/* Header */}
      <div className={`relative overflow-hidden text-white`}
           style={{ background: currentStyle.gradient || `linear-gradient(135deg, ${getGradient()})` }}>
        <div className="absolute inset-0 bg-black/20" />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between mb-4">
            <Button
              variant="ghost"
              className="text-white hover:text-white/80 hover:bg-white/20"
              onClick={() => router.push("/styles")}
            >
              <ChevronLeft className="mr-2 h-4 w-4" />
              <span>Back to Styles</span>
            </Button>
            <UserMenu />
          </div>
          
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="py-8"
          >
            <h1 className="text-4xl font-bold mb-4">{currentStyle.name}</h1>
            <p className="text-xl text-white/90">
              {currentStyle.description || "Choose a template to transform your photo"}
            </p>
          </motion.div>
        </div>
      </div>

      {/* Templates Grid */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2, duration: 0.6 }}
        >
          <h2 className="text-2xl font-bold mb-8 text-gray-900 dark:text-white">
            Select Your Template
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {currentStyle.templates?.map((template, index) => (
              <motion.div
                key={template.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 * index, duration: 0.5 }}
              >
                <Card
                  className={`relative overflow-hidden cursor-pointer transition-all duration-300 hover:scale-105 hover:shadow-xl ${
                    selectedTemplate?.id === template.id ? "ring-2 ring-purple-600" : ""
                  }`}
                  onClick={() => handleTemplateSelect(template)}
                >
                  {selectedTemplate?.id === template.id && (
                    <div className="absolute top-2 right-2 z-10 bg-purple-600 text-white rounded-full p-1">
                      <Check className="w-4 h-4" />
                    </div>
                  )}
                  
                  <CardContent className="p-0">
                    {/* Template Preview */}
                    <div className="relative h-48 bg-gray-100 dark:bg-gray-800">
                      {template.preview_image_url ? (
                        <img
                          src={template.preview_image_url}
                          alt={template.name}
                          className="absolute inset-0 w-full h-full object-cover"
                          onError={(e) => {
                            // Show placeholder on error
                            const target = e.target as HTMLImageElement;
                            target.style.display = 'none';
                          }}
                        />
                      ) : null}
                      <div className="absolute inset-0 flex items-center justify-center"
                           style={{ display: template.preview_image_url ? 'none' : 'flex' }}>
                        <div className={`p-3 rounded-lg bg-gradient-to-br ${currentStyle.gradient || getGradient()} text-white/20`}>
                          <Sparkles className="w-12 h-12" />
                        </div>
                      </div>
                    </div>
                    
                    {/* Template Info */}
                    <div className="p-4">
                      <h3 className="font-semibold mb-1 text-gray-900 dark:text-white">
                        {template.name}
                      </h3>
                      <p className="text-sm text-gray-600 dark:text-gray-400">
                        {template.description || "Transform your photo with this style"}
                      </p>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            )) || []}
          </div>

          {/* CTA Section */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.5, duration: 0.6 }}
            className="mt-12 text-center"
          >
            <div className="bg-white dark:bg-gray-800 rounded-xl p-8 shadow-lg max-w-2xl mx-auto">
              <h3 className="text-xl font-semibold mb-4 text-gray-900 dark:text-white">
                Ready to Transform Your Photo?
              </h3>
              <p className="text-gray-600 dark:text-gray-400 mb-6">
                Select a template above to continue to the upload page
              </p>
              <div className="inline-flex items-center gap-2 bg-purple-100 dark:bg-purple-900/30 px-4 py-2 rounded-full">
                <PointsIcon className="w-4 h-4 text-purple-600 dark:text-purple-400" />
                <span className="text-purple-700 dark:text-purple-300 font-medium">
                  {currentStyle.generation_cost || 2} points per transformation
                </span>
              </div>
            </div>
          </motion.div>
        </motion.div>
      </div>
    </div>
  );
}