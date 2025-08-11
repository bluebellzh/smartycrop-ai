"use client";

import { useState, useCallback, useEffect } from "react";
import { useRouter, useParams, useSearchParams } from "next/navigation";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { ChevronLeft, Upload, Sparkles, AlertCircle, Check } from "lucide-react";
import { motion } from "framer-motion";
import { useDropzone } from "react-dropzone";
import Image from "next/image";
import { useAuth } from "@/contexts/AuthContext";
import { PointsIcon } from "@/components/ui/points-icon";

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

const styleInfo: Record<string, { name: string; gradient: string; cost: number }> = {
  "one-line": { name: "One-Line Drawing", gradient: "from-purple-600 to-pink-600", cost: 2 },
  "watercolor": { name: "Watercolor Painting", gradient: "from-cyan-500 to-blue-600", cost: 2 },
  "oil-painting": { name: "Oil Painting", gradient: "from-amber-500 to-orange-600", cost: 2 },
};

export default function StyleCreatePage() {
  const router = useRouter();
  const params = useParams();
  const searchParams = useSearchParams();
  const { user } = useAuth();
  
  const style = params.style as string;
  const templates = styleTemplates[style] || [];
  
  const [selectedTemplate, setSelectedTemplate] = useState<string>(
    searchParams.get("template") || templates[0]?.id || ""
  );
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const info = styleInfo[style] || { name: "Style", gradient: "from-gray-600 to-gray-700", cost: 2 };

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (file) {
      setUploadedFile(file);
      const url = URL.createObjectURL(file);
      setPreviewUrl(url);
      setError(null);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      "image/*": [".png", ".jpg", ".jpeg", ".webp"],
    },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024, // 10MB
  });

  const handleGenerate = async () => {
    if (!uploadedFile) {
      setError("Please upload an image first");
      return;
    }

    if (!user) {
      const currentTemplate = selectedTemplate;
      router.push(`/login?redirect=/styles/${style}/create?template=${currentTemplate}&message=Please sign in to apply styles`);
      return;
    }

    if (user.points_balance < info.cost) {
      setError(`Insufficient points. You need ${info.cost} points for this style.`);
      return;
    }

    setIsProcessing(true);
    setError(null);

    try {
      // TODO: Implement API call to generate style
      // For now, simulate processing
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      // Navigate to result page (with mock job ID)
      const mockJobId = Math.random().toString(36).substring(7);
      router.push(`/styles/${style}/result/${mockJobId}`);
    } catch (err) {
      setError("Failed to generate style. Please try again.");
      setIsProcessing(false);
    }
  };

  useEffect(() => {
    return () => {
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
      }
    };
  }, [previewUrl]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800">
      {/* Header */}
      <div className={`relative overflow-hidden bg-gradient-to-r ${info.gradient} text-white`}>
        <div className="absolute inset-0 bg-black/20" />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <Button
            variant="ghost"
            className="mb-4 text-white hover:text-white/80"
            onClick={() => router.push("/styles")}
          >
            <ChevronLeft className="mr-2" />
            Back to Styles
          </Button>
          
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <h1 className="text-3xl font-bold mb-2">{info.name}</h1>
            <p className="text-lg text-white/90">
              Choose a template to transform your photo
            </p>
          </motion.div>
        </div>
      </div>

      {/* Main Content - Two Column Layout */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="flex flex-col lg:flex-row gap-8">
          {/* Left Sidebar - Template Selection */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.2, duration: 0.6 }}
            className="w-full lg:w-80"
          >
            <h2 className="text-xl font-bold mb-4 text-gray-900 dark:text-white">
              Select Your Template
            </h2>
            <div className="space-y-3">
              {templates.map((template, index) => (
                <motion.div
                  key={template.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.1 + index * 0.05, duration: 0.5 }}
                >
                  <Card
                    className={`cursor-pointer transition-all duration-300 hover:shadow-lg ${
                      selectedTemplate === template.id 
                        ? "ring-2 ring-purple-600 shadow-lg" 
                        : "hover:ring-1 hover:ring-gray-300"
                    }`}
                    onClick={() => setSelectedTemplate(template.id)}
                  >
                    <CardContent className="p-4">
                      <div className="flex items-start gap-3">
                        {/* Template Preview */}
                        <div className="relative w-16 h-16 flex-shrink-0 bg-gray-200 dark:bg-gray-700 rounded-lg overflow-hidden">
                          <div className="absolute inset-0 flex items-center justify-center">
                            <Sparkles className={`w-6 h-6 ${
                              selectedTemplate === template.id 
                                ? "text-purple-600" 
                                : "text-gray-400"
                            }`} />
                          </div>
                        </div>
                        
                        {/* Template Info */}
                        <div className="flex-1">
                          <div className="flex items-center justify-between">
                            <h3 className="font-semibold text-gray-900 dark:text-white">
                              {template.name}
                            </h3>
                            {selectedTemplate === template.id && (
                              <div className="bg-purple-600 text-white rounded-full p-1">
                                <Check className="w-3 h-3" />
                              </div>
                            )}
                          </div>
                          <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
                            {template.description}
                          </p>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                </motion.div>
              ))}
            </div>
          </motion.div>

          {/* Right Main Area - Upload Section */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.3, duration: 0.6 }}
            className="flex-1"
          >
            <Card className="overflow-hidden">
              <CardContent className="p-8">
                <h2 className="text-2xl font-bold mb-6 text-gray-900 dark:text-white">
                  Upload Your Photo
                </h2>

              {/* Upload Zone */}
              <div
                {...getRootProps()}
                className={`border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition-all duration-300 ${
                  isDragActive
                    ? "border-purple-500 bg-purple-50 dark:bg-purple-900/20"
                    : "border-gray-300 dark:border-gray-600 hover:border-purple-400"
                }`}
              >
                <input {...getInputProps()} />
                
                {previewUrl ? (
                  <div className="space-y-4">
                    <div className="relative w-full max-w-md mx-auto aspect-square rounded-lg overflow-hidden bg-gray-100 dark:bg-gray-800">
                      <Image
                        src={previewUrl}
                        alt="Preview"
                        fill
                        className="object-contain"
                      />
                    </div>
                    <p className="text-gray-600 dark:text-gray-400">
                      Click or drag to replace image
                    </p>
                  </div>
                ) : (
                  <div className="space-y-4">
                    <div className="w-20 h-20 mx-auto bg-gray-100 dark:bg-gray-800 rounded-full flex items-center justify-center">
                      <Upload className="w-10 h-10 text-gray-400" />
                    </div>
                    <div>
                      <p className="text-lg font-medium text-gray-900 dark:text-white">
                        {isDragActive ? "Drop your image here" : "Drag & drop your image here"}
                      </p>
                      <p className="text-gray-600 dark:text-gray-400 mt-2">
                        or click to browse
                      </p>
                    </div>
                    <p className="text-sm text-gray-500 dark:text-gray-500">
                      Supports PNG, JPG, JPEG, WebP (max 10MB)
                    </p>
                  </div>
                )}
              </div>

              {/* Error Alert */}
              {error && (
                <Alert variant="destructive" className="mt-6">
                  <AlertCircle className="h-4 w-4" />
                  <AlertDescription>{error}</AlertDescription>
                </Alert>
              )}

              {/* Generate Button */}
              <div className="mt-8 space-y-4">
                <Button
                  onClick={handleGenerate}
                  disabled={!uploadedFile || isProcessing}
                  className={`w-full h-12 text-lg bg-gradient-to-r ${info.gradient} text-white hover:opacity-90 transition-opacity`}
                >
                  {isProcessing ? (
                    <>
                      <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin mr-3" />
                      Processing...
                    </>
                  ) : !user ? (
                    <>
                      <Sparkles className="mr-2" />
                      Sign In to Generate Style
                    </>
                  ) : (
                    <>
                      <Sparkles className="mr-2" />
                      Generate Style
                      <span className="ml-2 flex items-center">
                        {info.cost}
                        <PointsIcon className="ml-1 w-5 h-5" />
                      </span>
                    </>
                  )}
                </Button>

                {/* User Balance or Sign In Prompt */}
                {user ? (
                  <div className="text-center text-sm text-gray-600 dark:text-gray-400">
                    Your balance: {user.points_balance} <PointsIcon className="inline w-4 h-4" />
                  </div>
                ) : (
                  <div className="text-center text-sm text-gray-600 dark:text-gray-400">
                    <a href="/login" className="text-purple-600 hover:text-purple-700 underline">
                      Sign in
                    </a> to apply artistic styles ({info.cost} points per style)
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Info Card */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.4, duration: 0.6 }}
            className="mt-8"
          >
            <Card>
              <CardContent className="p-6">
                <h3 className="font-semibold mb-3 text-gray-900 dark:text-white">
                  What happens next?
                </h3>
                <ul className="space-y-2 text-sm text-gray-600 dark:text-gray-400">
                  <li className="flex items-start">
                    <span className="text-purple-600 mr-2">1.</span>
                    Your photo will be processed with AI technology
                  </li>
                  <li className="flex items-start">
                    <span className="text-purple-600 mr-2">2.</span>
                    The selected {info.name.toLowerCase()} style ({templates.find(t => t.id === selectedTemplate)?.name?.toLowerCase() || 'custom'}) will be applied
                  </li>
                  <li className="flex items-start">
                    <span className="text-purple-600 mr-2">3.</span>
                    You&apos;ll receive a high-quality artistic transformation
                  </li>
                  <li className="flex items-start">
                    <span className="text-purple-600 mr-2">4.</span>
                    Download and share your masterpiece!
                  </li>
                </ul>
              </CardContent>
            </Card>
          </motion.div>
          </motion.div>
        </div>
      </div>
    </div>
  );
}