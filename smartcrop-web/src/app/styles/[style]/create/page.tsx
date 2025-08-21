"use client";

import { useState, useCallback, useEffect } from "react";
import { useRouter, useParams, useSearchParams } from "next/navigation";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { ChevronLeft, Upload, Sparkles, AlertCircle, Check, Loader2 } from "lucide-react";
import { motion } from "framer-motion";
import { useDropzone } from "react-dropzone";
import { useAuth } from "@/contexts/AuthContext";
import { PointsIcon } from "@/components/ui/points-icon";
import { apiClient, type Style, type StyleTemplate, type AIModel } from "@/lib/api";
import { toast } from "@/lib/toast";
import { UserMenu } from "@/components/shared/UserMenu";



export default function StyleCreatePage() {
  const router = useRouter();
  const params = useParams();
  const searchParams = useSearchParams();
  const { user } = useAuth();
  
  const styleCode = params.style as string;
  
  const [currentStyle, setCurrentStyle] = useState<Style | null>(null);
  const [models, setModels] = useState<AIModel[]>([]);
  const [selectedModel, setSelectedModel] = useState<AIModel | null>(null);
  const [selectedTemplate, setSelectedTemplate] = useState<StyleTemplate | null>(null);
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadStyleData = useCallback(async () => {
    try {
      setIsLoading(true);
      const [stylesRes, modelsRes] = await Promise.all([
        apiClient.getAvailableStyles(),
        apiClient.getStyleModels()
      ]);
      
      const foundStyle = stylesRes.styles.find(s => s.code === styleCode);
      if (!foundStyle) {
        toast.error('Style not found');
        router.push('/styles');
        return;
      }
      
      setCurrentStyle(foundStyle);
      setModels(modelsRes.models.filter(m => m.supports_styles.includes(styleCode)));
      
      // Set default selections
      const defaultModel = modelsRes.models.find(m => m.code === 'flux_dev');
      if (defaultModel) setSelectedModel(defaultModel);
      
      if (foundStyle.templates && foundStyle.templates.length > 0) {
        // Use local template images
        foundStyle.templates = foundStyle.templates.map(t => ({
          ...t,
          preview_image_url: `/images/templates/${styleCode}/${t.code}/preview.jpg`,
          thumbnail_image_url: `/images/templates/${styleCode}/${t.code}/thumbnail.jpg`
        }));
        
        const templateParam = searchParams.get("template");
        const defaultTemplate = templateParam 
          ? foundStyle.templates.find(t => t.code === templateParam) || foundStyle.templates[0]
          : foundStyle.templates[0];
        setSelectedTemplate(defaultTemplate);
      }
    } catch (error) {
      console.error('Failed to load style data:', error);
      toast.error('Failed to load style data');
    } finally {
      setIsLoading(false);
    }
  }, [styleCode, router, searchParams]);

  // Load style data on mount
  useEffect(() => {
    loadStyleData();
  }, [loadStyleData]);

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
    if (!uploadedFile || !currentStyle || !selectedModel) {
      setError("Please upload an image and select options first");
      return;
    }

    if (!user) {
      const currentTemplate = selectedTemplate?.code || '';
      router.push(`/login?redirect=/styles/${styleCode}/create?template=${currentTemplate}&message=Please sign in to apply styles`);
      return;
    }

    if (user.points_balance < currentStyle.generation_cost) {
      setError(`Insufficient points. You need ${currentStyle.generation_cost} points for this style.`);
      return;
    }

    setIsProcessing(true);
    setError(null);

    try {
      const response = await apiClient.generateStyle(uploadedFile, {
        style_code: currentStyle.code,
        model_code: selectedModel.code,
        template_code: selectedTemplate?.code
      });
      
      // Navigate to result page with real job ID
      router.push(`/styles/${styleCode}/result/${response.job_id}`);
    } catch (_err) {
      setError(_err instanceof Error ? _err.message : "Failed to generate style. Please try again.");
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
          >
            <h1 className="text-2xl font-bold mb-1">{currentStyle.name}</h1>
            <p className="text-base text-white/90">
              {currentStyle.description || "Choose a template to transform your photo"}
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
              {currentStyle.templates?.map((template, index) => (
                <motion.div
                  key={template.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.1 + index * 0.05, duration: 0.5 }}
                >
                  <Card
                    className={`cursor-pointer transition-all duration-300 hover:shadow-lg ${
                      selectedTemplate?.id === template.id 
                        ? "ring-2 ring-purple-600 shadow-lg" 
                        : "hover:ring-1 hover:ring-gray-300"
                    }`}
                    onClick={() => setSelectedTemplate(template)}
                  >
                    <CardContent className="p-3">
                      <div className="relative">
                        {/* Template Preview Image */}
                        <div className="relative w-full aspect-square bg-gray-100 dark:bg-gray-800 rounded-lg overflow-hidden">
                          {template.preview_image_url ? (
                            <img
                              src={template.preview_image_url}
                              alt={template.name}
                              className="absolute inset-0 w-full h-full object-cover"
                              onError={(e) => {
                                // Show placeholder on error
                                const target = e.target as HTMLImageElement;
                                target.style.display = 'none';
                                const placeholder = target.nextElementSibling as HTMLElement;
                                if (placeholder) placeholder.style.display = 'flex';
                              }}
                            />
                          ) : (
                            <div className="absolute inset-0 flex items-center justify-center">
                              <Sparkles className={`w-8 h-8 ${
                                selectedTemplate?.id === template.id 
                                  ? "text-purple-600" 
                                  : "text-gray-400"
                              }`} />
                            </div>
                          )}
                        </div>
                        
                        {/* Template Name Overlay */}
                        <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/70 to-transparent p-3">
                          <div className="flex items-center justify-between">
                            <h3 className="font-semibold text-white text-sm">
                              {template.name}
                            </h3>
                            {selectedTemplate?.id === template.id && (
                              <div className="bg-purple-600 text-white rounded-full p-1">
                                <Check className="w-3 h-3" />
                              </div>
                            )}
                          </div>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                </motion.div>
              )) || []}
            </div>

            {/* Model Selection */}
            <h2 className="text-xl font-bold mb-4 mt-8 text-gray-900 dark:text-white">
              Select AI Model
            </h2>
            <div className="space-y-3">
              {models.map((model) => (
                <Card
                  key={model.id}
                  className={`cursor-pointer transition-all duration-300 hover:shadow-lg ${
                    selectedModel?.id === model.id 
                      ? "ring-2 ring-purple-600 shadow-lg" 
                      : "hover:ring-1 hover:ring-gray-300"
                  }`}
                  onClick={() => setSelectedModel(model)}
                >
                  <CardContent className="p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <h3 className="font-semibold text-gray-900 dark:text-white">
                          {model.name}
                        </h3>
                        <p className="text-sm text-gray-600 dark:text-gray-400">
                          {model.provider}
                        </p>
                      </div>
                      {selectedModel?.id === model.id && (
                        <div className="bg-purple-600 text-white rounded-full p-1">
                          <Check className="w-3 h-3" />
                        </div>
                      )}
                    </div>
                  </CardContent>
                </Card>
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
                  className="w-full h-12 text-lg text-white hover:opacity-90 transition-opacity"
                  style={{ background: currentStyle?.gradient || `linear-gradient(135deg, ${getGradient()})` }}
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
                        {currentStyle?.generation_cost || 2}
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
                    </a> to apply artistic styles ({currentStyle?.generation_cost || 2} points per style)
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
                    The selected {currentStyle?.name?.toLowerCase() || 'style'} ({selectedTemplate?.name?.toLowerCase() || 'custom'}) will be applied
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