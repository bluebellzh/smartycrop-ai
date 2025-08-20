"use client";

import { useState, useEffect } from "react";
import { useRouter, useParams } from "next/navigation";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Download, RefreshCw, ChevronLeft, Sparkles, Palette } from "lucide-react";
import { motion } from "framer-motion";
import { ImageIcon } from "lucide-react"
import Image from "next/image";
import { PointsIcon } from "@/components/ui/points-icon";
import { useAuth } from "@/contexts/AuthContext";
import { apiClient, type StyleJob } from "@/lib/api";
import { UserMenu } from "@/components/shared/UserMenu";
import { StyleBackgroundSelector, type BackgroundOption } from "@/components/styles/StyleBackgroundSelector";
import { StyleBackgroundService } from "@/lib/styleBackgroundService";
import { toast } from "@/lib/toast";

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
  const [showComparison, setShowComparison] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [backgroundOption, setBackgroundOption] = useState<BackgroundOption>({ type: 'transparent' });
  const [processedImageUrl, setProcessedImageUrl] = useState<string | null>(null);
  const [showBackgroundPanel, setShowBackgroundPanel] = useState(false);

  const info = styleInfo[style] || { name: "Style", gradient: "from-gray-600 to-gray-700", hdCost: 2 };

  useEffect(() => {
    let pollTimeout: NodeJS.Timeout;
    
    const fetchJobStatus = async () => {
      try {
        // Use apiClient which handles authentication properly
        const data = await apiClient.getStyleJobStatus(jobId);
        setJobStatus(data);

        // If job is still processing, poll again
        if (data.status === "pending" || data.status === "processing") {
          pollTimeout = setTimeout(fetchJobStatus, 2000);
        } else {
          setIsLoading(false);
        }
      } catch (err) {
        console.error("Error fetching job status:", err);
        
        // Check if it's an authentication error
        if (err instanceof Error && err.message.includes('Authentication required')) {
          // Don't redirect, just show error
          setError("Session expired. Please refresh the page and try again.");
        } else {
          setError(err instanceof Error ? err.message : "Failed to load result");
        }
        setIsLoading(false);
      }
    };

    fetchJobStatus();
    
    // Cleanup timeout on unmount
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
        
        // If background is applied, download with background
        if (backgroundOption.type !== 'transparent') {
          await StyleBackgroundService.downloadWithBackground(
            processedImageUrl || fullUrl,
            backgroundOption,
            `${style}_styled_with_background_${jobId}.png`
          );
        } else {
          // Simple download without background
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

  // Apply background when option changes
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

  const _handleShare = () => {
    if (navigator.share) {
      navigator.share({
        title: `My ${info.name} Creation`,
        text: "Check out my AI-generated artwork!",
        url: window.location.href,
      });
    } else {
      // Fallback to copy link
      navigator.clipboard.writeText(window.location.href);
      alert("Link copied to clipboard!");
    }
  };

  const handleTryAnother = () => {
    router.push(`/styles/${style}`);
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex flex-col">
        {/* Header */}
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

        {/* Progress Content - Similar to extract pages */}
        <div className="flex-1 flex items-center justify-center p-8">
          <Card className="max-w-md w-full">
            <CardContent className="p-8">
              <div className="text-center mb-8">
                <div className="w-16 h-16 border-4 border-purple-600 border-t-transparent rounded-full animate-spin mx-auto mb-4" />
                <h2 className="text-2xl font-semibold mb-2">Creating Your Artwork</h2>
                <p className="text-gray-600">This usually takes 10-30 seconds</p>
              </div>

              {/* Progress Steps */}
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

              {/* Progress Bar */}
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
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800">
      {/* Header */}
      <div className={`relative overflow-hidden bg-gradient-to-r ${info.gradient} text-white`}>
        <div className="absolute inset-0 bg-black/20" />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between mb-4">
            <Button
              variant="ghost"
              className="text-white hover:text-white/80 hover:bg-white/20"
              onClick={() => router.push("/styles")}
            >
              <ChevronLeft className="mr-2 h-4 w-4" />
              <span>Back to Gallery</span>
            </Button>
            <UserMenu />
          </div>
          
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <h1 className="text-2xl font-bold mb-1">Your {info.name} is Ready!</h1>
            <p className="text-base text-white/90">
              Download or share your AI-generated masterpiece
            </p>
          </motion.div>
        </div>
      </div>

      {/* Result Section */}
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2, duration: 0.6 }}
        >
          {/* Comparison Toggle */}
          <div className="flex justify-center mb-6">
            <div className="inline-flex rounded-lg bg-white dark:bg-gray-800 shadow-sm p-1">
              <button
                onClick={() => setShowComparison(true)}
                className={`px-4 py-2 rounded-md transition-colors ${
                  showComparison
                    ? "bg-purple-600 text-white"
                    : "text-gray-600 dark:text-gray-400 hover:text-gray-900"
                }`}
              >
                Before & After
              </button>
              <button
                onClick={() => setShowComparison(false)}
                className={`px-4 py-2 rounded-md transition-colors ${
                  !showComparison
                    ? "bg-purple-600 text-white"
                    : "text-gray-600 dark:text-gray-400 hover:text-gray-900"
                }`}
              >
                Result Only
              </button>
            </div>
          </div>

          {/* Image Display */}
          <Card className="overflow-hidden mb-8">
            <CardContent className="p-0">
              <div className={`grid ${showComparison ? "md:grid-cols-2" : "md:grid-cols-1"} gap-0`}>
                {showComparison && (
                  <div className="relative">
                    <div className="absolute top-4 left-4 z-10 bg-black/50 text-white px-3 py-1 rounded-md text-sm">
                      Original
                    </div>
                    <div className="relative aspect-square bg-gray-100 dark:bg-gray-800">
                      {jobStatus?.original_url ? (
                        <Image
                          src={`${process.env.NEXT_PUBLIC_API_URL?.replace('/api/v1', '') || 'http://localhost:8000'}${jobStatus.original_url}`}
                          alt="Original"
                          fill
                          className="object-cover"
                          unoptimized
                        />
                      ) : (
                        <div className="absolute inset-0 flex items-center justify-center">
                          <ImageIcon className="w-20 h-20 text-gray-400" />
                        </div>
                      )}
                    </div>
                  </div>
                )}
                
                <div className="relative">
                  {showComparison && (
                    <div className="absolute top-4 left-4 z-10 bg-purple-600 text-white px-3 py-1 rounded-md text-sm">
                      Styled
                    </div>
                  )}
                  <div className="relative aspect-square bg-gray-100 dark:bg-gray-800">
                    {jobStatus?.result_url ? (
                      <Image
                        src={processedImageUrl || `${process.env.NEXT_PUBLIC_API_URL?.replace('/api/v1', '') || 'http://localhost:8000'}${jobStatus.result_url}`}
                        alt="Styled Result"
                        fill
                        className="object-cover"
                        unoptimized
                        key={processedImageUrl || jobStatus.result_url}
                      />
                    ) : (
                      <div className={`absolute inset-0 flex items-center justify-center bg-gradient-to-br ${info.gradient} opacity-20`}>
                        <Sparkles className="w-20 h-20 text-white" />
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Background Customization Panel */}
          <div className="mb-8">
            <Button
              onClick={() => setShowBackgroundPanel(!showBackgroundPanel)}
              variant="outline"
              className="mb-4"
            >
              <Palette className="mr-2 h-4 w-4" />
              {showBackgroundPanel ? 'Hide' : 'Customize'} Background
            </Button>
            
            {showBackgroundPanel && (
              <motion.div
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: 'auto' }}
                exit={{ opacity: 0, height: 0 }}
                transition={{ duration: 0.3 }}
              >
                <StyleBackgroundSelector
                  onBackgroundChange={setBackgroundOption}
                  currentBackground={backgroundOption}
                  styleType={style as 'one-line' | 'watercolor' | 'oil-painting'}
                />
              </motion.div>
            )}
          </div>

          {/* Action Buttons */}
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button
              onClick={handleDownload}
              size="lg"
              className="bg-gradient-to-r from-purple-600 to-pink-600 text-white hover:opacity-90"
            >
              <Download className="mr-2" />
              Download {backgroundOption.type !== 'transparent' ? 'with Background' : ''}
            </Button>
            
            {/* Share button - to be implemented later */}
            {/* <Button
              onClick={handleShare}
              size="lg"
              variant="outline"
            >
              <Share2 className="mr-2" />
              Share
            </Button> */}
            
            <Button
              onClick={handleTryAnother}
              size="lg"
              variant="outline"
            >
              <RefreshCw className="mr-2" />
              Try Another
            </Button>
          </div>

          {/* User Balance Info */}
          {user && (
            <div className="text-center mt-6 text-sm text-gray-600 dark:text-gray-400">
              Your balance: {user.points_balance} <PointsIcon className="inline w-4 h-4" />
            </div>
          )}

        </motion.div>
      </div>
    </div>
  );
}