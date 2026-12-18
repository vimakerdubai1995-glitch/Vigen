import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {accentSet, normalize, pop, sceneInOut} from '../anim';
import {FONT_DISPLAY, FONT_TEXT} from '../fonts';
import {Brand} from '../types';

// Рабочая зона сцены: выше субтитров и ниже верхней панели Instagram.
export const Stage: React.FC<{children: React.ReactNode; kicker?: string; brand: Brand; align?: 'center' | 'start'}> = ({
  children,
  kicker,
  brand,
  align = 'center',
}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  return (
    <div
      style={{
        position: 'absolute',
        left: 70,
        right: 70,
        top: 210,
        height: 1130,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: align === 'center' ? 'center' : 'flex-start',
        alignItems: 'center',
        gap: 40,
        ...sceneInOut(frame, durationInFrames),
      }}
    >
      {kicker ? <Kicker text={kicker} brand={brand} /> : null}
      {children}
    </div>
  );
};

export const Kicker: React.FC<{text: string; brand: Brand}> = ({text, brand}) => (
  <div
    style={{
      fontFamily: FONT_TEXT,
      fontWeight: 700,
      fontSize: 34,
      letterSpacing: 6,
      textTransform: 'uppercase',
      color: brand.accent,
      padding: '10px 26px',
      borderRadius: 999,
      border: `2px solid ${brand.accent}66`,
      background: `${brand.accent}14`,
    }}
  >
    {text}
  </div>
);

// Крупный заголовок: слова выпрыгивают по очереди, акцентные — цветом бренда.
export const PopText: React.FC<{
  text: string;
  accent?: string[];
  brand: Brand;
  size?: number;
  delay?: number;
  stagger?: number;
  colors?: Record<string, string>;
}> = ({text, accent, brand, size = 112, delay = 0, stagger = 3, colors}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const acc = accentSet(accent);
  const words = text.split(/\s+/).filter(Boolean);
  return (
    <div style={{maxWidth: 940, textAlign: 'center', textWrap: 'balance'} as React.CSSProperties}>
      {words.map((w, i) => {
        const p = pop(frame, fps, delay + i * stagger);
        const own = colors?.[normalize(w)];
        const isAccent = acc.has(normalize(w));
        const tint = own ?? (isAccent ? brand.accent : undefined);
        return (
          <span
            key={i}
            style={{
              fontFamily: FONT_DISPLAY,
              fontWeight: 900,
              fontSize: size,
              lineHeight: 1.04,
              letterSpacing: -1.5,
              color: tint ?? '#fff',
              display: 'inline-block',
              margin: `0 ${size * 0.13}px`,
              opacity: Math.min(1, p * 1.4),
              transform: `translateY(${(1 - p) * 60}px) scale(${0.7 + 0.3 * p})`,
              textShadow: tint ? `0 0 50px ${tint}77` : '0 6px 30px rgba(0,0,0,0.5)',
            }}
          >
            {w}
          </span>
        );
      })}
    </div>
  );
};

// Окно в стиле приложения (как у «контент-системы»): точки, заголовок, тело.
export const Window: React.FC<{title: string; children: React.ReactNode; brand: Brand; width?: number}> = ({
  title,
  children,
  brand,
  width = 920,
}) => (
  <div
    style={{
      width,
      borderRadius: 34,
      background: 'linear-gradient(180deg, rgba(30,33,40,0.96), rgba(18,20,25,0.96))',
      border: '2px solid rgba(255,255,255,0.09)',
      boxShadow: `0 40px 120px rgba(0,0,0,0.55), 0 0 0 1px ${brand.accent}10`,
      overflow: 'hidden',
    }}
  >
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        gap: 14,
        padding: '22px 30px',
        borderBottom: '2px solid rgba(255,255,255,0.06)',
        background: 'rgba(255,255,255,0.02)',
      }}
    >
      {['#ff5f57', '#febc2e', '#28c840'].map((c) => (
        <div key={c} style={{width: 20, height: 20, borderRadius: 10, background: c}} />
      ))}
      <div
        style={{
          marginLeft: 18,
          fontFamily: FONT_TEXT,
          fontWeight: 600,
          fontSize: 30,
          color: 'rgba(255,255,255,0.75)',
        }}
      >
        {title}
      </div>
    </div>
    <div style={{padding: '18px 34px 30px'}}>{children}</div>
  </div>
);

// Наклейка-стикер («САМОЕ ДИКОЕ»).
export const Sticker: React.FC<{text: string; brand: Brand; delay?: number}> = ({text, brand, delay = 10}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = pop(frame, fps, delay, 9);
  return (
    <div
      style={{
        alignSelf: 'flex-end',
        marginRight: -10,
        marginBottom: -78,
        zIndex: 2,
        fontFamily: FONT_DISPLAY,
        fontWeight: 900,
        fontSize: 40,
        textTransform: 'uppercase',
        color: '#111',
        background: brand.accent,
        padding: '12px 26px',
        borderRadius: 14,
        transform: `rotate(5deg) scale(${p})`,
        boxShadow: `0 14px 40px ${brand.accent}66`,
      }}
    >
      {text}
    </div>
  );
};
