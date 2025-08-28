"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import Image from "next/image";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Sparkles, ArrowLeft } from "lucide-react";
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
  style_icon?: string;
}

// Get template preview image URL with professional template support
const getTemplatePreviewUrl = (styleCode: string, templateCode: string) => {
  // Use professional template images for professional style
  if (styleCode === 'professional') {
    if (templateCode === 'male' || templateCode === 'executive' || templateCode === 'outdoor' || templateCode === 'creative') {
      return '/images/templates/professional/male/preview.webp';
    } else if (templateCode === 'female' || templateCode === 'corporate') {
      return '/images/templates/professional/female/preview.webp';
    }
  }
  return `/images/templates/${styleCode}/${templateCode}/preview.webp`;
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
    case "professional":
      return "from-gray-600 to-slate-700";
    default:
      return "from-indigo-600 to-purple-600";
  }
};

// Portfolio examples using existing demo images including professional templates
const portfolioExamples = [
  {
    image: "/images/templates/professional/male/preview.webp",
    caption: "Professional LinkedIn headshot - Executive business portrait",
    tags: ["LinkedIn headshot", "professional portrait", "business photo"],
    style: "professional"
  },
  {
    image: "/images/templates/professional/female/preview.webp",
    caption: "Corporate headshot - Professional business portrait",
    tags: ["corporate portrait", "real estate agent", "professional headshot"],
    style: "professional"
  },
  {
    image: "/images/templates/professional/male/preview.webp",
    caption: "Creative professional - Modern business portrait",
    tags: ["professional photo", "LinkedIn profile", "business headshot"],
    style: "professional"
  },
  {
    image: "/images/style-samples/one-line-sample.webp",
    caption: "Faceless portrait custom - Minimalist couple art",
    tags: ["faceless portrait", "couple portrait", "minimalist art"],
    style: "one-line"
  },
  {
    image: "/images/style-samples/watercolor-sample.webp",
    caption: "Pet memorial portrait - Rainbow bridge watercolor art",
    tags: ["pet memorial", "rainbow bridge", "pet portrait"],
    style: "watercolor"
  },
  {
    image: "/images/style-samples/oil-painting-sample.webp",
    caption: "Anniversary portrait gift - Classic oil painting style",
    tags: ["anniversary gift", "couple portrait", "oil painting"],
    style: "oil-painting"
  }
];


export default function TemplatesPage() {
  const router = useRouter();
  const [templates, setTemplates] = useState<TemplateWithStyle[]>([]);
  const [filteredTemplates, setFilteredTemplates] = useState<TemplateWithStyle[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [selectedCategory] = useState('all');
  const [, setHoveredTemplate] = useState<string | null>(null);

  useEffect(() => {
    loadTemplates();
  }, []);

  useEffect(() => {
    filterTemplates();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedCategory, templates]);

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
            <h1 className="text-4xl font-bold mb-3">Custom Portrait from Photo | LinkedIn Headshots | Real Estate Agent Photos</h1>
            <p className="text-lg text-white/90">
              Transform photos into professional headshots for LinkedIn, real estate agents, and business profiles. 
              Create custom digital portraits, pet memorial art, faceless portraits, couple illustrations. Instant AI generation.
            </p>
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
              {filteredTemplates.map((template, index) => {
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
            
          </>
        )}
      </div>

      {/* Pet Portrait Section */}
      <div className="bg-gradient-to-br from-purple-50 to-pink-50 dark:from-purple-900/20 dark:to-pink-900/20 py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h2 className="text-3xl font-bold text-center mb-8 text-gray-900 dark:text-white">
            Custom Pet Portraits from Photo
          </h2>
          <div className="grid md:grid-cols-3 gap-6">
            <Card className="p-6">
              <h3 className="text-xl font-semibold mb-3 text-gray-900 dark:text-white">
                Pet Memorial Portraits
              </h3>
              <p className="text-gray-600 dark:text-gray-400 mb-4">
                Rainbow bridge & sympathy gifts
              </p>
              <ul className="space-y-2 text-sm text-gray-600 dark:text-gray-400">
                <li>• Pet loss memorial art</li>
                <li>• Rainbow bridge portraits</li>
                <li>• Pet remembrance gifts</li>
                <li>• Sympathy pet portraits</li>
              </ul>
            </Card>
            <Card className="p-6">
              <h3 className="text-xl font-semibold mb-3 text-gray-900 dark:text-white">
                Living Pet Portraits
              </h3>
              <p className="text-gray-600 dark:text-gray-400 mb-4">
                Celebrate your furry friends
              </p>
              <ul className="space-y-2 text-sm text-gray-600 dark:text-gray-400">
                <li>• Dog portrait custom</li>
                <li>• Cat portrait digital</li>
                <li>• Multi-pet portraits</li>
                <li>• Pet birthday gifts</li>
              </ul>
            </Card>
            <Card className="p-6">
              <h3 className="text-xl font-semibold mb-3 text-gray-900 dark:text-white">
                Pet Art Styles
              </h3>
              <p className="text-gray-600 dark:text-gray-400 mb-4">
                Various artistic styles
              </p>
              <ul className="space-y-2 text-sm text-gray-600 dark:text-gray-400">
                <li>• Watercolor pet art</li>
                <li>• Line art pet portrait</li>
                <li>• Oil painting pets</li>
                <li>• Cartoon pet portraits</li>
              </ul>
            </Card>
          </div>
        </div>
      </div>

      {/* Human Portrait Section */}
      <div className="bg-gradient-to-br from-indigo-50 to-purple-50 dark:from-indigo-900/20 dark:to-purple-900/20 py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h2 className="text-3xl font-bold text-center mb-8 text-gray-900 dark:text-white">
            Custom Portrait Illustrations from Photos
          </h2>
          <div className="grid md:grid-cols-4 gap-6">
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-3 text-gray-900 dark:text-white">
                Couple Portraits
              </h3>
              <ul className="space-y-2 text-sm text-gray-600 dark:text-gray-400">
                <li>• Wedding portraits</li>
                <li>• Anniversary gifts</li>
                <li>• Engagement art</li>
                <li>• Valentine portraits</li>
              </ul>
            </Card>
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-3 text-gray-900 dark:text-white">
                Family Portraits
              </h3>
              <ul className="space-y-2 text-sm text-gray-600 dark:text-gray-400">
                <li>• Custom family art</li>
                <li>• Baby portraits</li>
                <li>• Generation photos</li>
                <li>• Holiday cards</li>
              </ul>
            </Card>
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-3 text-gray-900 dark:text-white">
                Faceless Portraits
              </h3>
              <ul className="space-y-2 text-sm text-gray-600 dark:text-gray-400">
                <li>• Minimalist style</li>
                <li>• Silhouette art</li>
                <li>• Abstract portraits</li>
                <li>• Modern decor</li>
              </ul>
            </Card>
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-3 text-gray-900 dark:text-white">
                Professional & Real Estate
              </h3>
              <ul className="space-y-2 text-sm text-gray-600 dark:text-gray-400">
                <li>• LinkedIn headshots</li>
                <li>• Real estate agent photos</li>
                <li>• Realtor profile pictures</li>
                <li>• MLS listing photos</li>
                <li>• Broker headshots</li>
                <li>• Business portraits</li>
                <li>• Corporate team photos</li>
                <li>• Real estate photo editing</li>
              </ul>
            </Card>
          </div>
        </div>
      </div>

      {/* Portfolio Gallery */}
      <div className="bg-white dark:bg-gray-800 py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h2 className="text-3xl font-bold text-center mb-8 text-gray-900 dark:text-white">
            Portrait Commission Examples
          </h2>
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {portfolioExamples.map((example, index) => (
              <div key={index} className="group cursor-pointer">
                <div className="relative aspect-square rounded-xl overflow-hidden shadow-lg hover:shadow-xl transition-shadow">
                  <Image
                    src={example.image}
                    alt={example.caption}
                    fill
                    className="object-cover group-hover:scale-105 transition-transform duration-300"
                  />
                  <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent opacity-0 group-hover:opacity-100 transition-opacity">
                    <div className="absolute bottom-0 p-4 text-white">
                      <p className="text-sm font-semibold mb-2">{example.caption}</p>
                      <div className="flex flex-wrap gap-1">
                        {example.tags.map((tag, i) => (
                          <span key={i} className="text-xs bg-white/20 backdrop-blur-sm px-2 py-1 rounded">
                            {tag}
                          </span>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* FAQ Section for SEO */}
      <div className="bg-gray-50 dark:bg-gray-900 py-16">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <h2 className="text-3xl font-bold text-center mb-8 text-gray-900 dark:text-white">
            Frequently Asked Questions
          </h2>
          <div className="space-y-6">
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-2 text-gray-900 dark:text-white">
                Can you create pet memorial portraits?
              </h3>
              <p className="text-gray-600 dark:text-gray-400">
                Yes! We specialize in pet memorial art including rainbow bridge portraits. Our watercolor style is particularly popular for pet sympathy gifts.
              </p>
            </Card>
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-2 text-gray-900 dark:text-white">
                Do you offer faceless portraits from photos?
              </h3>
              <p className="text-gray-600 dark:text-gray-400">
                Absolutely! Our one-line art style specializes in minimalist faceless portraits perfect for modern decor and couple illustrations.
              </p>
            </Card>
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-2 text-gray-900 dark:text-white">
                How much does a custom portrait cost?
              </h3>
              <p className="text-gray-600 dark:text-gray-400">
                Just 2 credits per portrait - a fraction of traditional portrait commission prices. Much more affordable than Etsy or Fiverr alternatives.
              </p>
            </Card>
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-2 text-gray-900 dark:text-white">
                Is this better than Etsy portrait artists?
              </h3>
              <p className="text-gray-600 dark:text-gray-400">
                We offer instant delivery with no 2-week wait times, no back-and-forth revisions, and consistent quality at a fraction of the cost.
              </p>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
}