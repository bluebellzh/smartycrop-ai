"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Palette, Sparkles, Square, Brush } from "lucide-react";
import { cn } from "@/lib/utils";

export interface BackgroundOption {
  type: 'shadow-blob' | 'morandi-solid' | 'morandi-gradient' | 'transparent' | 'white';
  value?: string;
  gradient?: {
    start: string;
    end: string;
    direction: 'vertical' | 'horizontal' | 'diagonal';
  };
  shadowConfig?: {
    color: string;
    opacity: number;
    blur: number;
    offsetX: number;
    offsetY: number;
    scale: number;
  };
}

// Morandi color palette - muted, sophisticated colors
const MORANDI_COLORS = {
  dustyRose: '#D4A5A5',
  sage: '#A8BFAA',
  warmGray: '#C4B5A0',
  softBeige: '#E8DCC4',
  mutedBlue: '#9BA8B5',
  terracotta: '#C9705F',
  olive: '#8B9474',
  mauve: '#B8A1B6',
  sand: '#D6C4A8',
  stone: '#A39B8B',
};

// Preset shadow configurations
const SHADOW_PRESETS = [
  {
    name: 'Soft Blob',
    config: {
      color: '#E5E5E5',
      opacity: 0.6,
      blur: 80,
      offsetX: 0,
      offsetY: 20,
      scale: 0.9,
    }
  },
  {
    name: 'Artistic Shadow',
    config: {
      color: '#D0D0D0',
      opacity: 0.4,
      blur: 100,
      offsetX: -20,
      offsetY: 30,
      scale: 0.85,
    }
  },
  {
    name: 'Subtle Glow',
    config: {
      color: '#F0F0F0',
      opacity: 0.8,
      blur: 60,
      offsetX: 0,
      offsetY: 0,
      scale: 1.1,
    }
  },
  {
    name: 'Deep Shadow',
    config: {
      color: '#B0B0B0',
      opacity: 0.5,
      blur: 120,
      offsetX: 30,
      offsetY: 40,
      scale: 0.95,
    }
  },
];

// Morandi gradient presets
const GRADIENT_PRESETS = [
  {
    name: 'Dawn',
    gradient: {
      start: MORANDI_COLORS.dustyRose,
      end: MORANDI_COLORS.softBeige,
      direction: 'vertical' as const,
    }
  },
  {
    name: 'Forest',
    gradient: {
      start: MORANDI_COLORS.sage,
      end: MORANDI_COLORS.olive,
      direction: 'diagonal' as const,
    }
  },
  {
    name: 'Dusk',
    gradient: {
      start: MORANDI_COLORS.mauve,
      end: MORANDI_COLORS.mutedBlue,
      direction: 'horizontal' as const,
    }
  },
  {
    name: 'Desert',
    gradient: {
      start: MORANDI_COLORS.sand,
      end: MORANDI_COLORS.terracotta,
      direction: 'vertical' as const,
    }
  },
];

interface StyleBackgroundSelectorProps {
  onBackgroundChange: (option: BackgroundOption) => void;
  currentBackground?: BackgroundOption;
  styleType: 'one-line' | 'watercolor' | 'oil-painting';
}

export function StyleBackgroundSelector({
  onBackgroundChange,
  currentBackground,
  styleType,
}: StyleBackgroundSelectorProps) {
  const [selectedTab, setSelectedTab] = useState('shadow');

  // Get recommended backgrounds based on style type
  const getRecommendedPreset = () => {
    switch (styleType) {
      case 'one-line':
        // One-line art looks great with soft shadow blobs
        return SHADOW_PRESETS[0];
      case 'watercolor':
        // Watercolor pairs well with Morandi gradients
        return GRADIENT_PRESETS[0];
      case 'oil-painting':
        // Oil paintings look good with solid Morandi colors
        return { color: MORANDI_COLORS.warmGray };
      default:
        return SHADOW_PRESETS[0];
    }
  };

  return (
    <Card className="p-4">
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold">Customize Background</h3>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => {
              const recommended = getRecommendedPreset();
              if ('config' in recommended) {
                onBackgroundChange({
                  type: 'shadow-blob',
                  shadowConfig: recommended.config,
                });
              } else if ('gradient' in recommended) {
                onBackgroundChange({
                  type: 'morandi-gradient',
                  gradient: recommended.gradient,
                });
              } else if ('color' in recommended) {
                onBackgroundChange({
                  type: 'morandi-solid',
                  value: recommended.color,
                });
              }
            }}
          >
            <Sparkles className="w-4 h-4 mr-2" />
            Use Recommended
          </Button>
        </div>

        <Tabs value={selectedTab} onValueChange={setSelectedTab} className="w-full">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="shadow">
              <Brush className="w-4 h-4 mr-1" />
              Shadow
            </TabsTrigger>
            <TabsTrigger value="morandi">
              <Palette className="w-4 h-4 mr-1" />
              Morandi
            </TabsTrigger>
            <TabsTrigger value="gradient">
              <Square className="w-4 h-4 mr-1" />
              Gradient
            </TabsTrigger>
            <TabsTrigger value="basic">
              Basic
            </TabsTrigger>
          </TabsList>

          <TabsContent value="shadow" className="space-y-3">
            <p className="text-sm text-gray-600">
              Artistic shadow blobs that complement your artwork
            </p>
            <div className="grid grid-cols-2 gap-2">
              {SHADOW_PRESETS.map((preset) => (
                <Button
                  key={preset.name}
                  variant="outline"
                  size="sm"
                  className={cn(
                    "h-20 flex flex-col items-center justify-center relative overflow-hidden",
                    currentBackground?.type === 'shadow-blob' && 
                    currentBackground?.shadowConfig?.blur === preset.config.blur &&
                    "ring-2 ring-purple-500"
                  )}
                  onClick={() => onBackgroundChange({
                    type: 'shadow-blob',
                    shadowConfig: preset.config,
                  })}
                >
                  <div 
                    className="absolute inset-0 opacity-30"
                    style={{
                      background: `radial-gradient(circle at center, ${preset.config.color} 0%, transparent 70%)`,
                      filter: `blur(${preset.config.blur / 4}px)`,
                    }}
                  />
                  <span className="relative z-10 text-xs font-medium">
                    {preset.name}
                  </span>
                </Button>
              ))}
            </div>
          </TabsContent>

          <TabsContent value="morandi" className="space-y-3">
            <p className="text-sm text-gray-600">
              Sophisticated muted colors inspired by Giorgio Morandi
            </p>
            <div className="grid grid-cols-5 gap-2">
              {Object.entries(MORANDI_COLORS).map(([name, color]) => (
                <Button
                  key={name}
                  variant="outline"
                  size="sm"
                  className={cn(
                    "h-16 p-0 overflow-hidden",
                    currentBackground?.type === 'morandi-solid' && 
                    currentBackground?.value === color &&
                    "ring-2 ring-purple-500"
                  )}
                  onClick={() => onBackgroundChange({
                    type: 'morandi-solid',
                    value: color,
                  })}
                >
                  <div 
                    className="w-full h-full"
                    style={{ backgroundColor: color }}
                  />
                </Button>
              ))}
            </div>
          </TabsContent>

          <TabsContent value="gradient" className="space-y-3">
            <p className="text-sm text-gray-600">
              Subtle gradients using Morandi color palette
            </p>
            <div className="grid grid-cols-2 gap-2">
              {GRADIENT_PRESETS.map((preset) => (
                <Button
                  key={preset.name}
                  variant="outline"
                  size="sm"
                  className={cn(
                    "h-20 p-0 overflow-hidden relative",
                    currentBackground?.type === 'morandi-gradient' && 
                    currentBackground?.gradient?.start === preset.gradient.start &&
                    "ring-2 ring-purple-500"
                  )}
                  onClick={() => onBackgroundChange({
                    type: 'morandi-gradient',
                    gradient: preset.gradient,
                  })}
                >
                  <div 
                    className="absolute inset-0"
                    style={{
                      background: `linear-gradient(${
                        preset.gradient.direction === 'horizontal' ? '90deg' :
                        preset.gradient.direction === 'diagonal' ? '135deg' : '180deg'
                      }, ${preset.gradient.start}, ${preset.gradient.end})`,
                    }}
                  />
                  <span className="relative z-10 text-xs font-medium bg-white/80 px-2 py-1 rounded">
                    {preset.name}
                  </span>
                </Button>
              ))}
            </div>
          </TabsContent>

          <TabsContent value="basic" className="space-y-3">
            <p className="text-sm text-gray-600">
              Simple background options
            </p>
            <div className="grid grid-cols-2 gap-2">
              <Button
                variant="outline"
                size="sm"
                className={cn(
                  "h-16",
                  currentBackground?.type === 'white' && "ring-2 ring-purple-500"
                )}
                onClick={() => onBackgroundChange({ type: 'white', value: '#FFFFFF' })}
              >
                White
              </Button>
              <Button
                variant="outline"
                size="sm"
                className={cn(
                  "h-16",
                  currentBackground?.type === 'transparent' && "ring-2 ring-purple-500"
                )}
                onClick={() => onBackgroundChange({ type: 'transparent' })}
              >
                Transparent
              </Button>
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </Card>
  );
}