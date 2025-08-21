"use client";

import { useState, useEffect } from "react";
import { useRouter, useParams } from "next/navigation";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Download, RefreshCw, ChevronLeft, Sparkles, Palette, Layers, Eye, EyeOff } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { ImageIcon } from "lucide-react"
import Image from "next/image";
import { PointsIcon } from "@/components/ui/points-icon";
import { useAuth } from "@/contexts/AuthContext";
import { apiClient, type StyleJob } from "@/lib/api";
import { UserMenu } from "@/components/shared/UserMenu";
import { StyleBackgroundSelector, type BackgroundOption } from "@/components/styles/StyleBackgroundSelector";
import { StyleBackgroundService } from "@/lib/styleBackgroundService";
import { toast } from "@/lib/toast";
import { cn } from "@/lib/utils";

const styleInfo: Record<string, { name: string; gradient: string; hdCost: number }> = {
  "one-line": { name: "One-Line Drawing", gradient: "from-purple-600 to-pink-600", hdCost: 2 },
  "watercolor": { name: "Watercolor Painting", gradient: "from-cyan-500 to-blue-600", hdCost: 2 },
  "oil-painting": { name: "Oil Painting", gradient: "from-amber-500 to-orange-600", hdCost: 2 },
};

export default function StyleResultPage() {
  const router = useRouter();
  const params = useParams();
  const { user } = useAuth();
  
  const style = params.style as string;
  const jobId = params.jobId as string;
  
  const [isLoading, setIsLoading] = useState(true);
  const [jobStatus, setJobStatus] = useState<StyleJob | null>(null);
  const [showOriginal, setShowOriginal] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [backgroundOption, setBackgroundOption] = useState<BackgroundOption>({ type: 'transparent' });
  const [processedImageUrl, setProcessedImageUrl] = useState<string | null>(null);
  const [isPanelCollapsed, setIsPanelCollapsed] = useState(false);

  const info = styleInfo[style] || { name: "Style", gradient: "from-gray-600 to-gray-700", hdCost: 2 };
  
  // Only show Background Studio for one-line style with minimal template
  const showBackgroundStudio = style === 'one-line' && jobStatus?.template === 'minimal';

  useEffect(() => {
    let pollTimeout: NodeJS.Timeout;
    
    const fetchJobStatus = async () => {
      try {
        const data = await apiClient.getStyleJobStatus(jobId);
        setJobStatus(data);

        if (data.status === "pending" || data.status === "processing") {
          pollTimeout = setTimeout(fetchJobStatus, 2000);
        } else {
          setIsLoading(false);
        }
      } catch (err) {
        console.error("Error fetching job status:", err);
        
        if (err instanceof Error && err.message.includes('Authentication required')) {
          setError("Session expired. Please refresh the page and try again.");
        } else {
          setError(err instanceof Error ? err.message : "Failed to load result");
        }
        setIsLoading(false);
      }
    };

    fetchJobStatus();
    
    return () => {
      if (pollTimeout) {
        clearTimeout(pollTimeout);
      }
    };
  }, [jobId]);

  const handleDownload = async () => {
    if (jobStatus?.result_url) {
      try {
        const fullUrl = `${process.env.NEXT_PUBLIC_API_URL?.replace('/api/v1', '') || 'http://localhost:8000'}${jobStatus.result_url}`;
        
        if (backgroundOption.type !== 'transparent') {
          await StyleBackgroundService.downloadWithBackground(
            processedImageUrl || fullUrl,
            backgroundOption,
            `${style}_styled_with_background_${jobId}.png`
          );
        } else {
          const link = document.createElement('a');
          link.href = fullUrl;
          link.download = `${style}_styled_${jobId}.png`;
          link.click();
        }
      } catch (err) {
        console.error('Download failed:', err);
        toast.error('Failed to download image');
      }
    }
  };

  useEffect(() => {
    if (jobStatus?.result_url && backgroundOption.type !== 'transparent') {
      const fullUrl = `${process.env.NEXT_PUBLIC_API_URL?.replace('/api/v1', '') || 'http://localhost:8000'}${jobStatus.result_url}`;
      
      StyleBackgroundService.applyBackground(fullUrl, backgroundOption)
        .then(url => setProcessedImageUrl(url))
        .catch(err => {
          console.error('Failed to apply background:', err);
          toast.error('Failed to apply background');
        });
    } else {
      setProcessedImageUrl(null);
    }
  }, [backgroundOption, jobStatus?.result_url]);

  const handleTryAnother = () => {
    router.push(`/styles/${style}`);
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex flex-col">
        <div className="bg-white border-b">
          <div className="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between">
            <div className="flex items-center gap-4">
              <Button
                variant="ghost"
                size="icon"
                onClick={() => router.push('/styles')}
              >
                <ChevronLeft className="h-4 w-4" />
              </Button>
              <h1 className="text-xl font-semibold">Processing Your {info.name}</h1>
            </div>
          </div>
        </div>

        <div className="flex-1 flex items-center justify-center p-8">
          <Card className="max-w-md w-full">
            <CardContent className="p-8">
              <div className="text-center mb-8">
                <div className="w-16 h-16 border-4 border-purple-600 border-t-transparent rounded-full animate-spin mx-auto mb-4" />
                <h2 className="text-2xl font-semibold mb-2">Creating Your Artwork</h2>
                <p className="text-gray-600">This usually takes 10-30 seconds</p>
              </div>

              <div className="space-y-3">
                <div className="flex items-center gap-3">
                  <div className="w-5 h-5 rounded-full bg-green-500 flex items-center justify-center">
                    <svg className="w-3 h-3 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                    </svg>
                  </div>
                  <span className="text-sm">Image uploaded successfully</span>
                </div>
                
                <div className="flex items-center gap-3">
                  <div className="w-5 h-5 rounded-full bg-green-500 flex items-center justify-center">
                    <svg className="w-3 h-3 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                    </svg>
                  </div>
                  <span className="text-sm">Style parameters configured</span>
                </div>
                
                <div className="flex items-center gap-3">
                  <div className="w-5 h-5 border-2 border-purple-600 rounded-full animate-spin" />
                  <span className="text-sm font-medium text-purple-600">Applying {info.name.toLowerCase()}...</span>
                </div>
                
                <div className="flex items-center gap-3">
                  <div className="w-5 h-5 rounded-full border-2 border-gray-300" />
                  <span className="text-sm text-gray-400">Finalizing result</span>
                </div>
              </div>

              <div className="mt-8">
                <div className="w-full h-2 bg-gray-200 rounded-full overflow-hidden">
                  <div 
                    className="h-full bg-gradient-to-r from-purple-600 to-pink-600 transition-all duration-500"
                    style={{ width: '66%' }}
                  />
                </div>
                <p className="text-xs text-gray-500 mt-2 text-center">
                  Processing...
                </p>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    );
  }

  if (error || jobStatus?.status === "failed") {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800 flex items-center justify-center">
        <Card className="max-w-md mx-auto">
          <CardContent className="p-6 text-center">
            <div className="text-red-500 mb-4">
              <svg className="w-16 h-16 mx-auto" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <h2 className="text-xl font-semibold mb-2">Generation Failed</h2>
            <p className="text-gray-600 dark:text-gray-400 mb-4">
              {jobStatus?.error_message || error || "Something went wrong during generation"}
            </p>
            <Button onClick={handleTryAnother}>Try Again</Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      {/* Compact Header */}
      <div className="bg-white dark:bg-gray-800 border-b dark:border-gray-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-4">
              <Button
                variant="ghost"
                size="sm"
                onClick={() => router.push("/styles")}
                className="text-gray-600 hover:text-gray-900 dark:text-gray-400 dark:hover:text-gray-100"
              >
                <ChevronLeft className="mr-1 h-4 w-4" />
                Back
              </Button>
              <div className="hidden sm:block w-px h-8 bg-gray-200 dark:bg-gray-700" />
              <div className="hidden sm:block">
                <h1 className="text-lg font-semibold text-gray-900 dark:text-gray-100">
                  {info.name} Result
                </h1>
              </div>
            </div>
            
            <div className="flex items-center gap-4">
              {user && (
                <div className="hidden sm:flex items-center gap-1 text-sm text-gray-600 dark:text-gray-400">
                  <span>{user.points_balance}</span>
                  <PointsIcon className="w-4 h-4" />
                </div>
              )}
              <UserMenu />
            </div>
          </div>
        </div>
      </div>

      {/* Main Content Area */}
      <div className="flex flex-col lg:flex-row h-[calc(100vh-4rem)]">
        {/* Left Panel - Image Display */}
        <div className="flex-1 flex flex-col p-4 lg:p-6">
          {/* View Toggle */}
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <Button
                variant={showOriginal ? "outline" : "default"}
                size="sm"
                onClick={() => setShowOriginal(false)}
                className="gap-2"
              >
                <Sparkles className="h-4 w-4" />
                Styled
              </Button>
              <Button
                variant={showOriginal ? "default" : "outline"}
                size="sm"
                onClick={() => setShowOriginal(true)}
                className="gap-2"
              >
                <ImageIcon className="h-4 w-4" />
                Original
              </Button>
            </div>

            {/* Mobile Background Toggle */}
            {showBackgroundStudio && (
              <Button
                variant="outline"
                size="sm"
                onClick={() => setIsPanelCollapsed(!isPanelCollapsed)}
                className="lg:hidden gap-2"
              >
                <Palette className="h-4 w-4" />
                Background
              </Button>
            )}
          </div>

          {/* Image Container */}
          <div className="flex-1 relative bg-white dark:bg-gray-800 rounded-lg overflow-hidden shadow-sm">
            <AnimatePresence mode="wait">
              <motion.div
                key={showOriginal ? 'original' : 'styled'}
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                transition={{ duration: 0.3 }}
                className="absolute inset-0"
              >
                <div className="w-full h-full flex items-center justify-center p-4">
                  <div className="relative max-w-full max-h-full aspect-square">
                    {showOriginal && jobStatus?.original_url ? (
                      <Image
                        src={`${process.env.NEXT_PUBLIC_API_URL?.replace('/api/v1', '') || 'http://localhost:8000'}${jobStatus.original_url}`}
                        alt="Original"
                        width={800}
                        height={800}
                        className="object-contain rounded-lg"
                        unoptimized
                      />
                    ) : jobStatus?.result_url ? (
                      <Image
                        src={processedImageUrl || `${process.env.NEXT_PUBLIC_API_URL?.replace('/api/v1', '') || 'http://localhost:8000'}${jobStatus.result_url}`}
                        alt="Styled Result"
                        width={800}
                        height={800}
                        className="object-contain rounded-lg"
                        unoptimized
                        key={processedImageUrl || jobStatus.result_url}
                      />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center">
                        <ImageIcon className="w-20 h-20 text-gray-400" />
                      </div>
                    )}
                  </div>
                </div>

                {/* Image Label */}
                <div className="absolute top-4 left-4">
                  <div className={cn(
                    "px-3 py-1 rounded-md text-sm font-medium text-white",
                    showOriginal ? "bg-gray-600" : "bg-gradient-to-r " + info.gradient
                  )}>
                    {showOriginal ? 'Original' : 'Styled'}
                  </div>
                </div>
              </motion.div>
            </AnimatePresence>
          </div>

          {/* Action Buttons */}
          <div className="flex flex-wrap gap-3 mt-4">
            <Button
              onClick={handleDownload}
              size="default"
              className="flex-1 sm:flex-initial bg-gradient-to-r from-purple-600 to-pink-600 text-white hover:opacity-90"
            >
              <Download className="mr-2 h-4 w-4" />
              Download {backgroundOption.type !== 'transparent' ? 'with Background' : ''}
            </Button>
            
            <Button
              onClick={handleTryAnother}
              size="default"
              variant="outline"
              className="flex-1 sm:flex-initial"
            >
              <RefreshCw className="mr-2 h-4 w-4" />
              Try Another
            </Button>
          </div>
        </div>

        {/* Right Panel - Background Settings (Desktop) */}
        {showBackgroundStudio && (
          <div className={cn(
            "w-full lg:w-96 border-t lg:border-t-0 lg:border-l dark:border-gray-700 bg-white dark:bg-gray-800 transition-all duration-300",
            "lg:block",
            isPanelCollapsed ? "hidden" : "block"
          )}>
          <div className="h-full flex flex-col">
            {/* Panel Header */}
            <div className="p-4 border-b dark:border-gray-700">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Layers className="h-5 w-5 text-gray-600 dark:text-gray-400" />
                  <h2 className="text-lg font-semibold">Background Studio</h2>
                </div>
                <Button
                  variant="ghost"
                  size="icon"
                  onClick={() => setIsPanelCollapsed(true)}
                  className="hidden lg:flex"
                >
                  <EyeOff className="h-4 w-4" />
                </Button>
              </div>
              <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
                Customize your artwork background
              </p>
            </div>

            {/* Background Selector */}
            <div className="flex-1 overflow-y-auto p-4">
              <StyleBackgroundSelector
                onBackgroundChange={setBackgroundOption}
                currentBackground={backgroundOption}
                styleType={style as 'one-line' | 'watercolor' | 'oil-painting'}
              />
            </div>

            {/* Quick Actions */}
            <div className="p-4 border-t dark:border-gray-700">
              <div className="grid grid-cols-2 gap-2">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setBackgroundOption({ type: 'transparent' })}
                  className="text-xs"
                >
                  Reset
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => {
                    const recommended = style === 'one-line' 
                      ? { type: 'shadow-blob' as const, shadowConfig: { color: '#E5E5E5', opacity: 0.6, blur: 80, offsetX: 0, offsetY: 20, scale: 0.9 }}
                      : style === 'watercolor'
                      ? { type: 'morandi-gradient' as const, gradient: { start: '#D4A5A5', end: '#E8DCC4', direction: 'vertical' as const }}
                      : { type: 'morandi-solid' as const, value: '#C4B5A0' };
                    setBackgroundOption(recommended);
                  }}
                  className="text-xs"
                >
                  <Sparkles className="w-3 h-3 mr-1" />
                  Recommended
                </Button>
              </div>
            </div>
          </div>
        </div>
        )}

        {/* Collapsed Panel Button (Desktop) */}
        {showBackgroundStudio && isPanelCollapsed && (
          <div className="hidden lg:block">
            <Button
              variant="outline"
              size="icon"
              onClick={() => setIsPanelCollapsed(false)}
              className="absolute right-4 top-20 z-10"
            >
              <Eye className="h-4 w-4" />
            </Button>
          </div>
        )}
      </div>
    </div>
  );
}