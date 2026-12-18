import React from 'react';
import {AbsoluteFill, Audio, CalculateMetadataFunction, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Background} from './Background';
import {Captions} from './Captions';
import {ensureFonts} from './fonts';
import {Hero} from './scenes/Hero';
import {Media} from './scenes/Media';
import {Card, Checklist, Compare, Counter, Cta, Title} from './scenes/TextScenes';
import {Brand, ReelProps, Scene} from './types';

ensureFonts();

export const calculateReelMetadata: CalculateMetadataFunction<ReelProps> = ({props}) => {
  const fps = props.fps || 30;
  return {fps, durationInFrames: Math.max(1, Math.ceil(props.duration * fps))};
};

const SceneView: React.FC<{scene: Scene; brand: Brand}> = ({scene, brand}) => {
  switch (scene.type) {
    case 'title':
      return <Title scene={scene} brand={brand} />;
    case 'hero':
      return <Hero scene={scene} brand={brand} />;
    case 'counter':
      return <Counter scene={scene} brand={brand} />;
    case 'card':
      return <Card scene={scene} brand={brand} />;
    case 'checklist':
      return <Checklist scene={scene} brand={brand} />;
    case 'compare':
      return <Compare scene={scene} brand={brand} />;
    case 'clip':
    case 'image':
      return <Media scene={scene} brand={brand} />;
    case 'cta':
      return <Cta scene={scene} brand={brand} />;
    default:
      return null;
  }
};

const ProgressBar: React.FC<{brand: Brand}> = ({brand}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  return (
    <div style={{position: 'absolute', top: 0, left: 0, right: 0, height: 10, background: 'rgba(255,255,255,0.08)'}}>
      <div
        style={{
          width: `${(frame / Math.max(1, durationInFrames - 1)) * 100}%`,
          height: '100%',
          background: brand.accent,
          boxShadow: `0 0 18px ${brand.accent}`,
        }}
      />
    </div>
  );
};

export const Reel: React.FC<ReelProps> = (props) => {
  const {fps, brand, scenes, words} = props;
  return (
    <AbsoluteFill style={{backgroundColor: brand.bg}}>
      <Background brand={brand} />
      {scenes.map((s, i) => {
        const from = Math.round(s.start * fps);
        const to = Math.round(s.end * fps);
        return (
          <Sequence key={i} from={from} durationInFrames={Math.max(1, to - from)} name={`${i + 1}. ${s.type}`}>
            <SceneView scene={s} brand={brand} />
          </Sequence>
        );
      })}
      <Captions words={words} brand={brand} />
      {props.showProgress !== false ? <ProgressBar brand={brand} /> : null}
      {props.audio ? <Audio src={staticFile(props.audio)} /> : null}
      {props.music ? <Audio src={staticFile(props.music)} volume={props.musicVolume ?? 0.12} /> : null}
    </AbsoluteFill>
  );
};
