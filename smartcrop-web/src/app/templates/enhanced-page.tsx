"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Sparkles, ArrowLeft, Loader2, Filter, Palette, Brush, PenTool, Check } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { apiClient, type Style, type StyleTemplate } from "@/lib/api";
import { UserMenu } from "@/components/shared/UserMenu";
import { PointsIcon } from "@/components/ui/points-icon";
import { toast } from "@/lib/toast";
import { cn } from "@/lib/utils";

interface TemplateWithStyle extends StyleTemplate {
  style_code: string;
  style_name: string;
  style_gradient?: string;
  style_cost: number;
  style_icon?: string;
}

// Get template preview image URL
const getTemplatePreviewUrl = (styleCode: string, templateCode: string) => {
  return `/images/templates/${styleCode}/${templateCode}/preview.webp`;
};

// Style categories for filtering
const styleCategories = [
  { id: 'all', name: 'All Styles', icon: Sparkles },
  { id: 'one-line', name: 'One-Line Art', icon: PenTool },
  { id: 'watercolor', name: 'Watercolor', icon: Brush },
  { id: 'oil-painting', name: 'Oil Painting', icon: Palette }
];

export default function EnhancedTemplatesPage() {
  const router = useRouter();
  const [styles, setStyles] = useState<Style[]>([]);
  const [templates, setTemplates] = useState<TemplateWithStyle[]>([]);
  const [filteredTemplates, setFilteredTemplates] = useState<TemplateWithStyle[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [hoveredTemplate, setHoveredTemplate] = useState<string | null>(null);
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');

  useEffect(() => {
    loadTemplates();
  }, []);

  useEffect(() => {
    filterTemplates();
  }, [selectedCategory, templates]);

  const loadTemplates = async () => {
    try {
      setIsLoading(true);
      const response = await apiClient.getAvailableStyles();
      setStyles(response.styles);
      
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
              style_cost: style.generation_cost,
              style_icon: style.icon
            });
          });
        }
      });
      
      setTemplates(allTemplates);
      setFilteredTemplates(allTemplates);
    } catch (error) {
      console.error('Failed to load templates:', error);
      toast.error('Failed to load templates');
    } finally {
      setIsLoading(false);
    }
  };

  const filterTemplates = () => {
    if (selectedCategory === 'all') {
      setFilteredTemplates(templates);
    } else {
      setFilteredTemplates(templates.filter(t => t.style_code === selectedCategory));
    }
  };

  const groupedTemplates = filteredTemplates.reduce((acc, template) => {
    if (!acc[template.style_code]) {
      acc[template.style_code] = {
        style_name: template.style_name,
        style_gradient: template.style_gradient,
        style_icon: template.style_icon,
        templates: []
      };
    }
    acc[template.style_code].templates.push(template);
    return acc;
  }, {} as Record<string, { style_name: string; style_gradient?: string; style_icon?: string; templates: TemplateWithStyle[] }>);

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 via-white to-purple-50/20">
      {/* Fixed Header */}
      <div className="sticky top-0 z-40 bg-white/80 backdrop-blur-md border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            {/* Back Button */}
            <Button
              variant="ghost"
              onClick={() => router.push('/')}
              className="text-gray-700 hover:bg-gray-100"
            >
              <ArrowLeft className="mr-2 h-4 w-4" />
              Back
            </Button>

            {/* Title */}
            <h1 className="text-xl font-bold text-gray-900">Art Style Gallery</h1>

            {/* User Menu */}
            <UserMenu />
          </div>
        </div>
      </div>

      {/* Hero Section */}
      <div className="bg-gradient-to-r from-purple-600 via-pink-600 to-indigo-600 text-white py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-center"
          >
            <div className="inline-flex items-center gap-2 bg-white/20 backdrop-blur-sm px-4 py-2 rounded-full mb-6">
              <Sparkles className="w-4 h-4" />
              <span className="text-sm font-semibold">AI-Powered Art Generation</span>
            </div>
            <h1 className="text-5xl font-bold mb-4">Transform Your Photos into Art</h1>
            <p className="text-xl text-white/90 max-w-2xl mx-auto mb-8">
              Choose from our collection of artistic styles and templates to create stunning artwork from any photo
            </p>
            
            {/* Stats */}
            <div className="grid grid-cols-3 gap-8 max-w-2xl mx-auto">
              <div>
                <p className="text-3xl font-bold">{styles.length}</p>
                <p className="text-sm text-white/80">Art Styles</p>
              </div>
              <div>
                <p className="text-3xl font-bold">{templates.length}</p>
                <p className="text-sm text-white/80">Templates</p>
              </div>
              <div>
                <p className="text-3xl font-bold">5 sec</p>
                <p className="text-sm text-white/80">Generation Time</p>
              </div>
            </div>
          </motion.div>
        </div>
      </div>

      {/* Filter Bar */}
      <div className="sticky top-16 z-30 bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            {/* Category Filters */}
            <div className="flex items-center gap-2">
              <Filter className="w-4 h-4 text-gray-500 mr-2" />
              {styleCategories.map((category) => {
                const Icon = category.icon;
                return (
                  <Button
                    key={category.id}
                    variant={selectedCategory === category.id ? "default" : "outline"}
                    size="sm"
                    onClick={() => setSelectedCategory(category.id)}
                    className={cn(
                      "transition-all",
                      selectedCategory === category.id &&
                      "bg-gradient-to-r from-purple-600 to-pink-600 border-0 text-white"
                    )}
                  >
                    <Icon className="w-3.5 h-3.5 mr-1.5" />
                    {category.name}
                    {selectedCategory === category.id && (
                      <Check className="w-3.5 h-3.5 ml-1.5" />
                    )}
                  </Button>
                );
              })}
            </div>

            {/* Results Count */}
            <p className="text-sm text-gray-500">
              {filteredTemplates.length} template{filteredTemplates.length !== 1 ? 's' : ''}
            </p>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {isLoading ? (
          <div className="flex items-center justify-center h-64">
            <Loader2 className="w-8 h-8 animate-spin text-purple-600" />
          </div>
        ) : (
          <div className="space-y-12">
            {Object.entries(groupedTemplates).map(([styleCode, styleGroup]) => (
              <motion.div
                key={styleCode}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="space-y-6"
              >
                {/* Style Header */}
                <div className="flex items-center gap-4">
                  <div className="flex items-center gap-3">
                    <span className="text-3xl">{styleGroup.style_icon}</span>
                    <div>
                      <h2 className="text-2xl font-bold text-gray-900">{styleGroup.style_name}</h2>
                      <p className="text-sm text-gray-600">{styleGroup.templates.length} templates available</p>
                    </div>
                  </div>
                  <div 
                    className="h-1 flex-1 rounded-full opacity-20"
                    style={{ background: styleGroup.style_gradient }}
                  />
                </div>

                {/* Templates Grid */}
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {styleGroup.templates.map((template, index) => {
                    const templateKey = `${template.style_code}-${template.code}`;
                    return (
                      <motion.div
                        key={template.id}
                        initial={{ opacity: 0, scale: 0.95 }}
                        animate={{ opacity: 1, scale: 1 }}
                        transition={{ delay: index * 0.05 }}
                      >
                        <Card
                          className="relative overflow-hidden cursor-pointer transition-all duration-300 hover:scale-105 hover:shadow-2xl group"
                          onMouseEnter={() => setHoveredTemplate(templateKey)}
                          onMouseLeave={() => setHoveredTemplate(null)}
                          onClick={() => router.push(`/styles/${template.style_code}/create?template=${template.code}`)}
                        >
                          <CardContent className="p-0">
                            {/* Template Preview */}
                            <div className="relative aspect-[4/3] bg-gradient-to-br from-gray-100 to-gray-200 overflow-hidden">
                              <img
                                src={getTemplatePreviewUrl(template.style_code, template.code)}
                                alt={`${template.name}`}
                                className="absolute inset-0 w-full h-full object-cover transition-transform duration-700 group-hover:scale-110"
                                onError={(e) => {
                                  const target = e.target as HTMLImageElement;
                                  target.style.display = 'none';
                                  const fallback = target.nextElementSibling as HTMLElement;
                                  if (fallback) fallback.style.display = 'flex';
                                }}
                              />
                              
                              {/* Fallback */}
                              <div 
                                className="absolute inset-0 flex items-center justify-center"
                                style={{ 
                                  display: 'none',
                                  background: styleGroup.style_gradient 
                                }}
                              >
                                <span className="text-6xl opacity-50">{styleGroup.style_icon}</span>
                              </div>

                              {/* Template Badge */}
                              <div className="absolute top-3 left-3">
                                <div className="bg-white/90 backdrop-blur-sm px-3 py-1.5 rounded-lg shadow-md">
                                  <p className="text-xs font-bold text-gray-900">{template.name}</p>
                                </div>
                              </div>

                              {/* Cost Badge */}
                              <div className="absolute top-3 right-3">
                                <div className="bg-black/70 backdrop-blur-sm px-2.5 py-1.5 rounded-lg flex items-center gap-1">
                                  <PointsIcon className="w-3.5 h-3.5 text-white" />
                                  <span className="text-xs font-bold text-white">{template.style_cost}</span>
                                </div>
                              </div>
                              
                              {/* Hover Overlay */}
                              <AnimatePresence>
                                {hoveredTemplate === templateKey && (
                                  <motion.div
                                    initial={{ opacity: 0 }}
                                    animate={{ opacity: 1 }}
                                    exit={{ opacity: 0 }}
                                    className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/40 to-transparent flex items-end p-4"
                                  >
                                    <div className="w-full">
                                      <p className="text-white text-sm mb-3">{template.description}</p>
                                      <Button 
                                        size="sm" 
                                        className="w-full bg-white text-gray-900 hover:bg-gray-100"
                                      >
                                        <Sparkles className="w-3.5 h-3.5 mr-1.5" />
                                        Use This Template
                                      </Button>
                                    </div>
                                  </motion.div>
                                )}
                              </AnimatePresence>
                            </div>
                          </CardContent>
                        </Card>
                      </motion.div>
                    );
                  })}
                </div>
              </motion.div>
            ))}
          </div>
        )}
      </div>

      {/* CTA Section */}
      {!isLoading && filteredTemplates.length > 0 && (
        <div className="bg-gradient-to-r from-purple-600 to-pink-600 text-white py-12 mt-16">
          <div className="max-w-4xl mx-auto text-center px-4">
            <h3 className="text-2xl font-bold mb-4">Ready to Create Your Artwork?</h3>
            <p className="text-lg text-white/90 mb-6">
              Transform your photos into stunning art with just a few clicks
            </p>
            <Button
              size="lg"
              className="bg-white text-purple-600 hover:bg-gray-100"
              onClick={() => router.push('/extract')}
            >
              <Sparkles className="w-5 h-5 mr-2" />
              Start Creating Now
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}