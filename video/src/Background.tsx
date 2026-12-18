import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {Brand} from './types';

// Тёмная «студия»: два медленно плавающих свечения, сетка-пол и виньетка.
export const Background: React.FC<{brand: Brand}> = ({brand}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const g1x = 30 + Math.sin(t * 0.35) * 18;
  const g1y = 28 + Math.cos(t * 0.27) * 10;
  const g2x = 70 + Math.cos(t * 0.31) * 16;
  const g2y = 72 + Math.sin(t * 0.22) * 8;

  return (
    <AbsoluteFill style={{backgroundColor: brand.bg, overflow: 'hidden'}}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at ${g1x}% ${g1y}%, ${brand.accent}33 0%, transparent 42%),
                       radial-gradient(circle at ${g2x}% ${g2y}%, ${brand.accent2}2b 0%, transparent 45%)`,
        }}
      />
      {/* перспективная сетка в нижней части кадра */}
      <AbsoluteFill style={{perspective: 900, top: '58%'}}>
        <div
          style={{
            position: 'absolute',
            inset: '-40% -60% -10% -60%',
            transform: 'rotateX(68deg)',
            transformOrigin: 'top center',
            backgroundImage: `linear-gradient(${brand.accent}26 2px, transparent 2px),
                              linear-gradient(90deg, ${brand.accent}26 2px, transparent 2px)`,
            backgroundSize: '120px 120px',
            backgroundPosition: `0 ${(t * 40) % 120}px`,
            maskImage: 'linear-gradient(to bottom, transparent 0%, black 35%, transparent 100%)',
            WebkitMaskImage: 'linear-gradient(to bottom, transparent 0%, black 35%, transparent 100%)',
          }}
        />
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          backgroundImage: 'radial-gradient(rgba(255,255,255,0.05) 1.5px, transparent 1.5px)',
          backgroundSize: '26px 26px',
          opacity: 0.6,
        }}
      />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 45%, rgba(0,0,0,0.65) 100%)'}} />
    </AbsoluteFill>
  );
};
