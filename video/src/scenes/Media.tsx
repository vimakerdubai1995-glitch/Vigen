import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {clamp, ease, sceneInOut} from '../anim';
import {FONT_DISPLAY} from '../fonts';
import {Brand, MediaScene} from '../types';

// Ваши кадры: видео или фото на весь экран, медленный наезд, затемнение и подпись сверху.
export const Media: React.FC<{scene: MediaScene; brand: Brand}> = ({scene, brand}) => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const zoom = interpolate(frame, [0, durationInFrames], [1.04, 1.14], clamp);
  const src = staticFile(scene.src);
  const style: React.CSSProperties = {
    width: '100%',
    height: '100%',
    objectFit: scene.fit ?? 'cover',
    transform: `scale(${zoom})`,
  };
  const inOut = sceneInOut(frame, durationInFrames);
  return (
    <AbsoluteFill style={{opacity: inOut.opacity}}>
      {scene.type === 'clip' ? (
        <OffthreadVideo src={src} muted startFrom={Math.round((scene.startFrom ?? 0) * fps)} style={style} />
      ) : (
        <Img src={src} style={style} />
      )}
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(180deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0) 30%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.6) 100%)',
        }}
      />
      {scene.overlay ? (
        <div
          style={{
            position: 'absolute',
            top: 250,
            left: 70,
            right: 70,
            textAlign: 'center',
            fontFamily: FONT_DISPLAY,
            fontWeight: 900,
            fontSize: 92,
            lineHeight: 1.05,
            color: '#fff',
            textShadow: `0 6px 40px rgba(0,0,0,0.7), 0 0 40px ${brand.accent}55`,
            opacity: ease(frame, 4, 10),
            transform: `translateY(${(1 - ease(frame, 4, 10)) * 30}px)`,
          }}
        >
          {scene.overlay}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
