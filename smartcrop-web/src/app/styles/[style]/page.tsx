"use client";

import { useState } from "react";
import { useRouter, useParams } from "next/navigation";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { ChevronLeft, Sparkles, Check } from "lucide-react";
import { motion } from "framer-motion";

interface StyleTemplate {
  id: string;
  name: string;
  description: string;
  previewImage: string;
}

const styleTemplates: Record<string, StyleTemplate[]> = {
  "one-line": [
    {
      id: "minimal",
      name: "Minimal",
      description: "Clean continuous line, no facial details",
      previewImage: "/templates/one-line-minimal.jpg",
    },
    {
      id: "detailed",
      name: "Detailed",
      description: "Includes facial features and fine details",
      previewImage: "/templates/one-line-detailed.jpg",
    },
    {
      id: "flowing",
      name: "Flowing",
      description: "Artistic single-line flow",
      previewImage: "/templates/one-line-flowing.jpg",
    },
    {
      id: "abstract",
      name: "Abstract",
      description: "Creative interpretation with single line",
      previewImage: "/templates/one-line-abstract.jpg",
    },
  ],
  "watercolor": [
    {
      id: "soft-wash",
      name: "Soft Wash",
      description: "Light, dreamy effect (great for memorials)",
      previewImage: "/templates/watercolor-soft.jpg",
    },
    {
      id: "vibrant",
      name: "Vibrant",
      description: "Bold, saturated colors",
      previewImage: "/templates/watercolor-vibrant.jpg",
    },
    {
      id: "vintage",
      name: "Vintage",
      description: "Classic watercolor with muted tones",
      previewImage: "/templates/watercolor-vintage.jpg",
    },
    {
      id: "ethereal",
      name: "Ethereal",
      description: "Soft, heavenly style (perfect for pet memorials)",
      previewImage: "/templates/watercolor-ethereal.jpg",
    },
  ],
  "oil-painting": [
    {
      id: "classic",
      name: "Classic",
      description: "Traditional portrait style",
      previewImage: "/templates/oil-classic.jpg",
    },
    {
      id: "impressionist",
      name: "Impressionist",
      description: "Loose brushstrokes, vibrant",
      previewImage: "/templates/oil-impressionist.jpg",
    },
    {
      id: "modern",
      name: "Modern",
      description: "Bold colors and strokes",
      previewImage: "/templates/oil-modern.jpg",
    },
    {
      id: "renaissance",
      name: "Renaissance",
      description: "Old master technique",
      previewImage: "/templates/oil-renaissance.jpg",
    },
  ],
};

const styleInfo: Record<string, { name: string; gradient: string }> = {
  "one-line": { name: "One-Line Drawing", gradient: "from-purple-600 to-pink-600" },
  "watercolor": { name: "Watercolor Painting", gradient: "from-cyan-500 to-blue-600" },
  "oil-painting": { name: "Oil Painting", gradient: "from-amber-500 to-orange-600" },
};

export default function StyleCategoryPage() {
  const router = useRouter();
  const params = useParams();
  const style = params.style as string;
  const [selectedTemplate, setSelectedTemplate] = useState<string | null>(null);

  const templates = styleTemplates[style] || [];
  const info = styleInfo[style] || { name: "Style", gradient: "from-gray-600 to-gray-700" };

  const handleTemplateSelect = (templateId: string) => {
    setSelectedTemplate(templateId);
    // Navigate to create page with selected template
    router.push(`/styles/${style}/create?template=${templateId}`);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800">
      {/* Header */}
      <div className={`relative overflow-hidden bg-gradient-to-r ${info.gradient} text-white`}>
        <div className="absolute inset-0 bg-black/20" />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
          <Button
            variant="ghost"
            className="mb-6 text-white hover:text-white/80"
            onClick={() => router.push("/styles")}
          >
            <ChevronLeft className="mr-2" />
            Back to Gallery
          </Button>
          
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <h1 className="text-4xl font-bold mb-4">{info.name}</h1>
            <p className="text-xl text-white/90">
              Choose a template to transform your photo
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
            {templates.map((template, index) => (
              <motion.div
                key={template.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 * index, duration: 0.5 }}
              >
                <Card
                  className={`relative overflow-hidden cursor-pointer transition-all duration-300 hover:scale-105 hover:shadow-xl ${
                    selectedTemplate === template.id ? "ring-2 ring-purple-600" : ""
                  }`}
                  onClick={() => handleTemplateSelect(template.id)}
                >
                  {selectedTemplate === template.id && (
                    <div className="absolute top-2 right-2 z-10 bg-purple-600 text-white rounded-full p-1">
                      <Check className="w-4 h-4" />
                    </div>
                  )}
                  
                  <CardContent className="p-0">
                    {/* Template Preview */}
                    <div className="relative h-48 bg-gray-200 dark:bg-gray-700">
                      <div className="absolute inset-0 flex items-center justify-center">
                        <div className={`p-3 rounded-lg bg-gradient-to-br ${info.gradient} text-white/20`}>
                          <Sparkles className="w-12 h-12" />
                        </div>
                      </div>
                      {/* Add actual preview images when available */}
                    </div>
                    
                    {/* Template Info */}
                    <div className="p-4">
                      <h3 className="font-semibold mb-1 text-gray-900 dark:text-white">
                        {template.name}
                      </h3>
                      <p className="text-sm text-gray-600 dark:text-gray-400">
                        {template.description}
                      </p>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            ))}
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
                <Sparkles className="w-4 h-4 text-purple-600 dark:text-purple-400" />
                <span className="text-purple-700 dark:text-purple-300 font-medium">
                  2 points per transformation
                </span>
              </div>
            </div>
          </motion.div>
        </motion.div>
      </div>
    </div>
  );
}