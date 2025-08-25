"use client";

import { useState, useEffect, useCallback } from "react";
import { useRouter, useParams } from "next/navigation";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Download, RefreshCw, ChevronLeft, Sparkles, Palette, Layers, Eye, EyeOff, Zap } from "lucide-react";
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
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { getImageStorage, type ImageMetadata } from "@/lib/imageStorage";

const styleInfo: Record<string, { name: string; gradient: string; hdCost: number }> = {
  "one-line": { name: "One-Line Drawing", gradient: "from-purple-600 to-pink-600", hdCost: 3 },
  "watercolor": { name: "Watercolor Painting", gradient: "from-cyan-500 to-blue-600", hdCost: 3 },
  "oil-painting": { name: "Oil Painting", gradient: "from-amber-500 to-orange-600", hdCost: 3 },
};

export default function StyleResultPage() {
  const router = useRouter();
  const params = useParams();
  const { user } = useAuth();
  
  const style = params.style as string;
  const jobId = params.jobId as string;
  
  const [isLoading, setIsLoading] = useState(true);
  const [jobStatus, setJobStatus] = useState<StyleJob | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [backgroundOption, setBackgroundOption] = useState<BackgroundOption>({ type: 'transparent' });
  const [processedImageUrl, setProcessedImageUrl] = useState<string | null>(null);
  const [isPanelCollapsed, setIsPanelCollapsed] = useState(false);
  const [activeTab, setActiveTab] = useState<'styled' | 'original' | 'hd'>('styled');
  const [hdImageUrl, setHdImageUrl] = useState<string | null>(null);
  const [isUpscaling, setIsUpscaling] = useState(false);
  const [hdGenerated, setHdGenerated] = useState(false);
  const [isMounted, setIsMounted] = useState(false);

  const info = styleInfo[style] || { name: "Style", gradient: "from-gray-600 to-gray-700", hdCost: 3 };
  
  // Only show Background Studio for one-line style with minimal template
  const showBackgroundStudio = style === 'one-line' && jobStatus?.template === 'minimal';

  // Helper function to get API URL consistently
  const getApiBaseUrl = () => {
    if (typeof window === 'undefined') return 'http://localhost:8000';
    return process.env.NEXT_PUBLIC_API_URL?.replace('/api/v1', '') || 'http://localhost:8000';
  };

  useEffect(() => {
    setIsMounted(true);
  }, []);

  // Cache images to IndexedDB for offline access
  const cacheJobImages = useCallback(async (job: StyleJob) => {
    if (!user) return;
    
    try {
      const storage = getImageStorage();
      const baseUrl = getApiBaseUrl();
      
      // Cache styled result image
      if (job.result_url) {
        const resultUrl = `${baseUrl}${job.result_url}`;
        const response = await fetch(resultUrl, {
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('access_token')}`
          }
        });
        
        if (response.ok) {
          const blob = await response.blob();
          const metadata: ImageMetadata = {
            key: `${user.id}_${jobId}_styled`,
            jobId: jobId,
            styleCode: style,
            styleName: styleInfo[style]?.name || style,
            templateCode: job.template || undefined,
            userId: user.id,
            timestamp: Date.now(),
            type: 'styled',
            url: job.result_url,
            size: blob.size,
            model: job.model || undefined,
            prompt: job.final_prompt || undefined,
            cost: job.points_charged || undefined
          };
          
          await storage.saveImage(metadata.key, blob, metadata);
          console.log('Cached styled image to gallery');
        }
      }
      
      // Cache original image if available
      if (job.original_url) {
        const originalUrl = `${baseUrl}${job.original_url}`;
        const response = await fetch(originalUrl, {
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('access_token')}`
          }
        });
        
        if (response.ok) {
          const blob = await response.blob();
          const metadata: ImageMetadata = {
            key: `${user.id}_${jobId}_original`,
            jobId: jobId,
            styleCode: style,
            styleName: styleInfo[style]?.name || style,
            userId: user.id,
            timestamp: Date.now(),
            type: 'original',
            url: job.original_url,
            size: blob.size
          };
          
          await storage.saveImage(metadata.key, blob, metadata);
          console.log('Cached original image to gallery');
        }
      }
    } catch (error) {
      console.error('Failed to cache images:', error);
      // Don't show error to user as caching is a background operation
    }
  }, [user, jobId, style]);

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
          
          // Cache completed images to IndexedDB
          if (data.status === "completed" && user && data.result_url) {
            cacheJobImages(data);
          }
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
  }, [jobId, user, cacheJobImages]);

  const handleDownload = async () => {
    try {
      let imageUrl: string | null = null;
      let fileName: string = '';

      if (activeTab === 'hd' && hdImageUrl) {
        // HD image download
        imageUrl = hdImageUrl;
        fileName = `${style}_hd_2048x2048_${jobId}.png`;
      } else if (activeTab === 'original' && jobStatus?.original_url) {
        // Original image download
        imageUrl = `${getApiBaseUrl()}${jobStatus.original_url}`;
        fileName = `${style}_original_${jobId}.png`;
      } else if (activeTab === 'styled' && jobStatus?.result_url) {
        // Styled image download (with or without background)
        if (backgroundOption.type !== 'transparent' && processedImageUrl) {
          // Download with background
          await StyleBackgroundService.downloadWithBackground(
            processedImageUrl,
            backgroundOption,
            `${style}_styled_with_background_${jobId}.png`
          );
          return; // Exit early as downloadWithBackground handles the download
        } else {
          // Download without background
          imageUrl = `${getApiBaseUrl()}${jobStatus.result_url}`;
          fileName = `${style}_styled_${jobId}.png`;
        }
      }

      if (imageUrl) {
        // Handle blob URLs differently
        if (imageUrl.startsWith('blob:')) {
          // For blob URLs, fetch the blob and create a download link
          const response = await fetch(imageUrl);
          const blob = await response.blob();
          const url = URL.createObjectURL(blob);
          const link = document.createElement('a');
          link.href = url;
          link.download = fileName;
          link.click();
          URL.revokeObjectURL(url);
        } else {
          // For regular URLs, direct download
          const link = document.createElement('a');
          link.href = imageUrl;
          link.download = fileName;
          link.click();
        }
      } else {
        toast.error('No image available to download');
      }
    } catch (err) {
      console.error('Download failed:', err);
      toast.error('Failed to download image');
    }
  };

  const handleDownloadHD = async () => {
    if (!user) {
      toast.error('Please log in to download HD images');
      return;
    }

    if (user.points_balance < info.hdCost) {
      toast.error(`Insufficient points. You need ${info.hdCost} points for HD download.`);
      return;
    }

    if (!jobStatus?.result_url) {
      toast.error('No image available to upscale');
      return;
    }

    // Clear any existing HD image before generating new one
    if (hdImageUrl && hdImageUrl.startsWith('blob:')) {
      URL.revokeObjectURL(hdImageUrl);
      setHdImageUrl(null);
    }
    setHdGenerated(false);
    setIsUpscaling(true);
    
    try {
      // Use the processed image (with background) if available, otherwise use the original result
      const imageUrlToUpscale = processedImageUrl || jobStatus.result_url;
      console.log('Upscaling image from URL:', imageUrlToUpscale);
      const result = await apiClient.upscaleStyleImage(imageUrlToUpscale, 2);
      
      if (result.success && result.image_data) {
        // Convert base64 to blob URL for display
        const byteCharacters = atob(result.image_data);
        const byteNumbers = new Array(byteCharacters.length);
        for (let i = 0; i < byteCharacters.length; i++) {
          byteNumbers[i] = byteCharacters.charCodeAt(i);
        }
        const byteArray = new Uint8Array(byteNumbers);
        const blob = new Blob([byteArray], { type: 'image/png' });
        
        // Revoke old URL if it exists to prevent memory leaks
        if (hdImageUrl && hdImageUrl.startsWith('blob:')) {
          URL.revokeObjectURL(hdImageUrl);
        }
        
        const url = URL.createObjectURL(blob);
        
        setHdImageUrl(url);
        setHdGenerated(true);
        setActiveTab('hd');
        
        // Cache HD image to gallery
        if (user) {
          const storage = getImageStorage();
          const metadata: ImageMetadata = {
            key: `${user.id}_${jobId}_hd`,
            jobId: jobId,
            styleCode: style,
            styleName: styleInfo[style]?.name || style,
            userId: user.id,
            timestamp: Date.now(),
            type: 'hd',
            size: blob.size,
            width: 2048,
            height: 2048
          };
          
          storage.saveImage(metadata.key, blob, metadata)
            .then(() => console.log('Cached HD image to gallery'))
            .catch(err => console.error('Failed to cache HD image:', err));
          
          // Update user points (subtract cost)
          user.points_balance -= info.hdCost;
        }
        
        toast.success(`HD image generated successfully! ${info.hdCost} points used.`);
      } else {
        toast.error(result.error || 'Failed to generate HD image');
      }
    } catch (err) {
      console.error('HD generation failed:', err);
      toast.error('Failed to generate HD image. Please try again.');
    } finally {
      setIsUpscaling(false);
    }
  };

  useEffect(() => {
    if (jobStatus?.result_url && backgroundOption.type !== 'transparent') {
      const fullUrl = `${getApiBaseUrl()}${jobStatus.result_url}`;
      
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

  // Cleanup blob URLs on unmount
  useEffect(() => {
    return () => {
      if (hdImageUrl && hdImageUrl.startsWith('blob:')) {
        URL.revokeObjectURL(hdImageUrl);
      }
      if (processedImageUrl && processedImageUrl.startsWith('blob:')) {
        URL.revokeObjectURL(processedImageUrl);
      }
    };
  }, []);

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
              {isMounted && user && (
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
          {/* Tabs */}
          <Tabs value={activeTab} onValueChange={(value) => setActiveTab(value as 'styled' | 'original' | 'hd')} className="flex-1 flex flex-col">
            <div className="flex items-center justify-between mb-4">
              <TabsList className="grid w-fit grid-cols-3">
                <TabsTrigger value="styled" className="gap-2">
                  <Sparkles className="h-4 w-4" />
                  Styled
                </TabsTrigger>
                <TabsTrigger value="original" className="gap-2">
                  <ImageIcon className="h-4 w-4" />
                  Original
                </TabsTrigger>
                <TabsTrigger value="hd" className="gap-2">
                  <Zap className="h-4 w-4" />
                  HD {!hdGenerated && <span className="text-xs">(Generate)</span>}
                </TabsTrigger>
              </TabsList>

              {/* Mobile Background Toggle */}
              {showBackgroundStudio && activeTab === 'styled' && (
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
            <div className="flex-1 relative bg-white dark:bg-gray-800 rounded-lg overflow-hidden shadow-sm mb-4">
              <TabsContent value="styled" className="absolute inset-0 m-0">
                <div className="w-full h-full flex items-center justify-center p-4">
                  <div className="relative w-full h-full flex items-center justify-center">
                    {isMounted && jobStatus?.result_url ? (
                      <div className="relative max-w-full max-h-full" style={{ width: '90%', height: '90%' }}>
                        <Image
                          src={processedImageUrl || `${getApiBaseUrl()}${jobStatus.result_url}`}
                          alt="Styled Result"
                          width={800}
                          height={800}
                          className="w-full h-full object-contain rounded-lg"
                          style={{ maxWidth: '100%', maxHeight: '100%' }}
                          unoptimized
                          key={processedImageUrl || jobStatus.result_url}
                        />
                      </div>
                    ) : (
                      <div className="w-full h-full flex items-center justify-center">
                        <ImageIcon className="w-20 h-20 text-gray-400" />
                      </div>
                    )}
                  </div>
                </div>
                <div className="absolute top-4 left-4">
                  <div className={cn("px-3 py-1 rounded-md text-sm font-medium text-white bg-gradient-to-r", info.gradient)}>
                    Styled
                  </div>
                </div>
              </TabsContent>

              <TabsContent value="original" className="absolute inset-0 m-0">
                <div className="w-full h-full flex items-center justify-center p-4">
                  <div className="relative w-full h-full flex items-center justify-center">
                    {isMounted && jobStatus?.original_url ? (
                      <div className="relative max-w-full max-h-full" style={{ width: '90%', height: '90%' }}>
                        <Image
                          src={`${getApiBaseUrl()}${jobStatus.original_url}`}
                          alt="Original"
                          width={800}
                          height={800}
                          className="w-full h-full object-contain rounded-lg"
                          style={{ maxWidth: '100%', maxHeight: '100%' }}
                          unoptimized
                        />
                      </div>
                    ) : (
                      <div className="w-full h-full flex items-center justify-center">
                        <ImageIcon className="w-20 h-20 text-gray-400" />
                      </div>
                    )}
                  </div>
                </div>
                <div className="absolute top-4 left-4">
                  <div className="px-3 py-1 rounded-md text-sm font-medium text-white bg-gray-600">
                    Original
                  </div>
                </div>
              </TabsContent>

              <TabsContent value="hd" className="absolute inset-0 m-0">
                <div className="w-full h-full flex items-center justify-center p-4">
                  {hdGenerated ? (
                    <div className="relative w-full h-full flex items-center justify-center">
                      {hdImageUrl ? (
                        <div className="relative max-w-full max-h-full" style={{ width: '90%', height: '90%' }}>
                          <Image
                            src={hdImageUrl}
                            alt="HD Result"
                            width={2048}
                            height={2048}
                            className="w-full h-full object-contain rounded-lg"
                            style={{ maxWidth: '100%', maxHeight: '100%' }}
                            unoptimized
                            priority
                          />
                        </div>
                      ) : (
                        <div className="w-full h-full flex items-center justify-center">
                          <div className="text-center">
                            <div className="w-16 h-16 border-4 border-purple-600 border-t-transparent rounded-full animate-spin mx-auto mb-4" />
                            <p className="text-gray-600">Generating HD image...</p>
                          </div>
                        </div>
                      )}
                    </div>
                  ) : (
                    <div className="flex flex-col items-center justify-center gap-4">
                      <div className="p-8 bg-gradient-to-br from-purple-50 to-pink-50 dark:from-purple-900/20 dark:to-pink-900/20 rounded-2xl">
                        <Zap className="w-16 h-16 text-purple-600 dark:text-purple-400" />
                      </div>
                      <h3 className="text-xl font-semibold text-gray-900 dark:text-gray-100">Generate HD Version</h3>
                      <p className="text-gray-600 dark:text-gray-400 text-center max-w-md">
                        Click the &quot;Generate HD (4K)&quot; button below to upscale your image to 2048×2048 resolution
                      </p>
                    </div>
                  )}
                </div>
                {hdGenerated && (
                  <div className="absolute top-4 left-4">
                    <div className="px-3 py-1 rounded-md text-sm font-medium text-white bg-gradient-to-r from-yellow-500 to-orange-500">
                      HD 2048×2048
                    </div>
                  </div>
                )}
              </TabsContent>
            </div>

            {/* Action Buttons - Centered */}
            <div className="flex justify-center gap-3">
              <Button
                onClick={handleDownload}
                size="default"
                className="bg-gradient-to-r from-purple-600 to-pink-600 text-white hover:opacity-90"
              >
                <Download className="mr-2 h-4 w-4" />
                Download
              </Button>
              
              {/* HD Generate/Download Button */}
              {!hdGenerated ? (
                <Button
                  onClick={handleDownloadHD}
                  size="default"
                  disabled={isUpscaling || !jobStatus?.result_url || (!!user && user.points_balance < info.hdCost)}
                  className="bg-gradient-to-r from-yellow-500 to-orange-500 text-white hover:opacity-90"
                >
                  {isUpscaling ? (
                    <>
                      <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin mr-2" />
                      Generating...
                    </>
                  ) : (
                    <>
                      <Zap className="mr-2 h-4 w-4" />
                      Generate HD (4K)
                      <span className="ml-2 flex items-center gap-1 text-xs font-semibold">
                        {info.hdCost} <PointsIcon className="w-3 h-3" />
                      </span>
                    </>
                  )}
                </Button>
              ) : (
                <Button
                  onClick={() => {
                    if (hdImageUrl) {
                      const link = document.createElement('a');
                      link.href = hdImageUrl;
                      link.download = `${style}_hd_2048x2048_${jobId}.png`;
                      link.click();
                    }
                  }}
                  size="default"
                  className="bg-gradient-to-r from-yellow-500 to-orange-500 text-white hover:opacity-90"
                  disabled={!hdImageUrl}
                >
                  <Download className="mr-2 h-4 w-4" />
                  Download HD
                </Button>
              )}
              
              <Button
                onClick={handleTryAnother}
                size="default"
                variant="outline"
              >
                <RefreshCw className="mr-2 h-4 w-4" />
                Try Another
              </Button>
            </div>
          </Tabs>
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