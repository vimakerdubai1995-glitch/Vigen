import React from 'react';
import {Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {clamp, ease, formatNumber, pop, tr} from '../anim';
import {FONT_DISPLAY, FONT_TEXT} from '../fonts';
import {Brand, ChecklistScene, CompareScene, CounterScene, CardScene, CtaScene, TitleScene} from '../types';
import {PopText, Stage, Sticker, Window} from './common';

type P<T> = {scene: T; brand: Brand};

export const Title: React.FC<P<TitleScene>> = ({scene, brand}) => (
  <Stage kicker={scene.kicker} brand={brand}>
    <PopText text={scene.text} accent={scene.accent} colors={scene.colors} brand={brand} size={scene.text.length > 40 ? 92 : 118} />
  </Stage>
);

// Большое число со счётчиком; если задан max — дуга-спидометр.
export const Counter: React.FC<P<CounterScene>> = ({scene, brand}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const runFor = Math.max(12, Math.min(45, durationInFrames * 0.6));
  const k = interpolate(frame, [3, 3 + runFor], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
  const from = scene.from ?? 0;
  const value = from + (scene.value - from) * k;
  const R = 425;
  const arcLen = Math.PI * R;
  const share = scene.max ? Math.min(1, value / scene.max) : 0;
  const finalText = formatNumber(scene.value, scene.decimals ?? 0, brand.lang);
  const units = finalText.length + (scene.prefix ?? '').length * 0.5 + (scene.suffix ?? '').length * 0.34;
  const size = Math.min(scene.max ? 210 : 250, Math.floor(900 / (units * 0.62)));

  return (
    <Stage kicker={scene.kicker} brand={brand}>
      <div style={{position: 'relative', width: 920, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        {scene.max ? (
          <svg width={920} height={480} viewBox="0 0 920 480" style={{position: 'absolute', top: -40}}>
            <path
              d={`M ${460 - R} 440 A ${R} ${R} 0 0 1 ${460 + R} 440`}
              fill="none"
              stroke="rgba(255,255,255,0.08)"
              strokeWidth={34}
              strokeLinecap="round"
            />
            <path
              d={`M ${460 - R} 440 A ${R} ${R} 0 0 1 ${460 + R} 440`}
              fill="none"
              stroke={brand.accent}
              strokeWidth={34}
              strokeLinecap="round"
              strokeDasharray={`${arcLen * share} ${arcLen}`}
              style={{filter: `drop-shadow(0 0 24px ${brand.accent})`}}
            />
          </svg>
        ) : null}
        <div
          style={{
            marginTop: scene.max ? 250 : 0,
            display: 'flex',
            alignItems: 'baseline',
            gap: 18,
            fontFamily: FONT_DISPLAY,
            fontWeight: 900,
            color: '#fff',
            fontVariantNumeric: 'tabular-nums',
          }}
        >
          {scene.prefix ? <span style={{fontSize: size * 0.55, color: brand.accent}}>{scene.prefix}</span> : null}
          <span style={{fontSize: size, lineHeight: 1, letterSpacing: -6, textShadow: `0 0 60px ${brand.accent}55`}}>
            {formatNumber(value, scene.decimals ?? 0, brand.lang)}
          </span>
          {scene.suffix ? <span style={{fontSize: size * 0.36, color: brand.accent}}>{scene.suffix}</span> : null}
        </div>
      </div>
      {scene.label ? (
        <div
          style={{
            fontFamily: FONT_DISPLAY,
            fontWeight: 800,
            fontSize: 64,
            color: '#fff',
            textAlign: 'center',
            opacity: ease(frame, 8, 10),
          }}
        >
          {scene.label}
        </div>
      ) : null}
      {scene.note ? (
        <div style={{fontFamily: FONT_TEXT, fontWeight: 500, fontSize: 32, color: 'rgba(255,255,255,0.5)'}}>{scene.note}</div>
      ) : null}
    </Stage>
  );
};

// Окно-карточка со строками «параметр — значение».
export const Card: React.FC<P<CardScene>> = ({scene, brand}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const step = Math.max(4, Math.min(14, (durationInFrames * 0.55) / Math.max(1, scene.rows.length)));
  return (
    <Stage kicker={scene.kicker} brand={brand}>
      {scene.badge ? <Sticker text={scene.badge} brand={brand} delay={scene.rows.length * step} /> : null}
      <Window title={scene.title} brand={brand}>
        {scene.rows.map((r, i) => {
          const p = ease(frame, 6 + i * step, 10);
          return (
            <div
              key={i}
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                gap: 30,
                padding: '26px 24px',
                margin: '10px -10px',
                borderRadius: 20,
                background: r.highlight ? `${brand.accent}1f` : 'transparent',
                border: r.highlight ? `2px solid ${brand.accent}88` : '2px solid transparent',
                borderBottom: r.highlight ? undefined : '2px solid rgba(255,255,255,0.06)',
                opacity: p,
                transform: `translateX(${(1 - p) * 60}px)`,
              }}
            >
              <span style={{fontFamily: FONT_TEXT, fontWeight: 600, fontSize: 40, color: 'rgba(255,255,255,0.62)'}}>
                {r.label}
              </span>
              <span
                style={{
                  fontFamily: FONT_DISPLAY,
                  fontWeight: 800,
                  fontSize: 48,
                  color: r.highlight ? brand.accent : '#fff',
                  textAlign: 'right',
                }}
              >
                {r.value}
              </span>
            </div>
          );
        })}
      </Window>
    </Stage>
  );
};

export const Checklist: React.FC<P<ChecklistScene>> = ({scene, brand}) => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const step = Math.max(5, (durationInFrames * 0.7) / Math.max(1, scene.items.length));
  return (
    <Stage kicker={scene.kicker} brand={brand}>
      {scene.title ? (
        <div style={{fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: 76, color: '#fff', textAlign: 'center'}}>
          {scene.title}
        </div>
      ) : null}
      <div style={{display: 'flex', flexDirection: 'column', gap: 26, width: 900}}>
        {scene.items.map((item, i) => {
          const d = 4 + i * step;
          const p = pop(frame, fps, d);
          const tick = ease(frame, d + 5, 8);
          return (
            <div
              key={i}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 30,
                padding: '26px 32px',
                borderRadius: 26,
                background: 'rgba(255,255,255,0.05)',
                border: '2px solid rgba(255,255,255,0.08)',
                opacity: Math.min(1, p * 1.5),
                transform: `translateY(${(1 - p) * 40}px)`,
              }}
            >
              <div
                style={{
                  width: 64,
                  height: 64,
                  flexShrink: 0,
                  borderRadius: 18,
                  background: tick > 0.05 ? brand.accent : 'transparent',
                  border: `4px solid ${brand.accent}`,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <svg width={38} height={38} viewBox="0 0 24 24">
                  <path
                    d="M4 12.5l5 5L20 6.5"
                    fill="none"
                    stroke="#111"
                    strokeWidth={3.4}
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeDasharray={24}
                    strokeDashoffset={24 * (1 - tick)}
                  />
                </svg>
              </div>
              <span style={{fontFamily: FONT_DISPLAY, fontWeight: 800, fontSize: 50, color: '#fff', lineHeight: 1.15}}>
                {item}
              </span>
            </div>
          );
        })}
      </div>
    </Stage>
  );
};

// Сравнение «было / стало»: левая колонка приглушена, правая — в акценте.
export const Compare: React.FC<P<CompareScene>> = ({scene, brand}) => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const rows = Math.max(scene.left.items.length, scene.right.items.length);
  const step = Math.max(4, (durationInFrames * 0.6) / Math.max(1, rows * 2));
  const col = (side: 'left' | 'right') => {
    const data = scene[side];
    const good = side === 'right';
    const p = pop(frame, fps, good ? 6 : 0);
    return (
      <div
        style={{
          flex: 1,
          borderRadius: 32,
          padding: '34px 28px',
          background: good ? `linear-gradient(180deg, ${brand.accent}26, ${brand.accent}0d)` : 'rgba(255,255,255,0.04)',
          border: good ? `3px solid ${brand.accent}` : '2px solid rgba(255,255,255,0.1)',
          boxShadow: good ? `0 0 60px ${brand.accent}33` : undefined,
          transform: `translateY(${(1 - p) * 70}px) scale(${good ? 1 + 0.03 * ease(frame, durationInFrames * 0.5, 10) : 1})`,
          opacity: Math.min(1, p * 1.4),
        }}
      >
        <div
          style={{
            fontFamily: FONT_DISPLAY,
            fontWeight: 900,
            fontSize: 60,
            color: good ? brand.accent : 'rgba(255,255,255,0.7)',
            marginBottom: 24,
            textAlign: 'center',
          }}
        >
          {data.title}
        </div>
        {data.items.map((it, i) => {
          const q = ease(frame, 10 + (i * 2 + (good ? 1 : 0)) * step, 8);
          return (
            <div
              key={i}
              style={{
                display: 'flex',
                gap: 14,
                alignItems: 'flex-start',
                padding: '16px 4px',
                borderTop: i ? '2px solid rgba(255,255,255,0.07)' : undefined,
                opacity: q,
                transform: `translateY(${(1 - q) * 20}px)`,
              }}
            >
              <span style={{fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: 40, color: good ? brand.accent : '#ff5f57'}}>
                {good ? '✓' : '✕'}
              </span>
              <span
                style={{
                  fontFamily: FONT_TEXT,
                  fontWeight: 700,
                  fontSize: 44,
                  lineHeight: 1.2,
                  color: good ? '#fff' : 'rgba(255,255,255,0.6)',
                }}
              >
                {it}
              </span>
            </div>
          );
        })}
      </div>
    );
  };
  return (
    <Stage kicker={scene.kicker} brand={brand}>
      <div style={{display: 'flex', gap: 26, width: 940, alignItems: 'stretch'}}>
        {col('left')}
        {col('right')}
      </div>
    </Stage>
  );
};

// Призыв: «Напиши в комментариях СЛОВО» + поле комментария, где слово печатается само.
export const Cta: React.FC<P<CtaScene>> = ({scene, brand}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const typed = Math.floor(interpolate(frame, [18, 18 + scene.keyword.length * 3], [0, scene.keyword.length], clamp));
  const sendP = pop(frame, fps, 22 + scene.keyword.length * 3);
  const pulse = 1 + 0.04 * Math.sin((frame / fps) * Math.PI * 2 * 1.2);
  return (
    <Stage kicker={scene.kicker} brand={brand}>
      <div style={{fontFamily: FONT_DISPLAY, fontWeight: 800, fontSize: 64, color: '#fff', textAlign: 'center'}}>
        {scene.text ?? tr(brand.lang, 'comment')}
      </div>
      <div
        style={{
          fontFamily: FONT_DISPLAY,
          fontWeight: 900,
          fontSize: Math.min(150, Math.floor(1500 / Math.max(1, scene.keyword.length))),
          letterSpacing: 2,
          whiteSpace: 'nowrap',
          color: '#111',
          background: brand.accent,
          padding: '10px 60px 20px',
          borderRadius: 40,
          transform: `scale(${pop(frame, fps, 4, 10) * pulse})`,
          boxShadow: `0 0 90px ${brand.accent}88`,
        }}
      >
        {scene.keyword}
      </div>
      <div
        style={{
          width: 900,
          display: 'flex',
          alignItems: 'center',
          gap: 20,
          padding: '22px 26px',
          borderRadius: 999,
          background: 'rgba(255,255,255,0.08)',
          border: '2px solid rgba(255,255,255,0.12)',
          opacity: ease(frame, 10, 8),
        }}
      >
        <div style={{width: 64, height: 64, borderRadius: 32, background: `linear-gradient(135deg, ${brand.accent}, ${brand.accent2})`}} />
        <div style={{flex: 1, minWidth: 0, whiteSpace: 'nowrap', overflow: 'hidden', fontFamily: FONT_TEXT, fontWeight: 600, fontSize: 40, color: typed ? '#fff' : 'rgba(255,255,255,0.4)'}}>
          {typed ? scene.keyword.slice(0, typed) : tr(brand.lang, 'placeholder')}
          {typed < scene.keyword.length && Math.floor(frame / 8) % 2 === 0 ? '|' : ''}
        </div>
        <div
          style={{
            fontFamily: FONT_TEXT,
            fontWeight: 700,
            fontSize: 36,
            color: brand.accent,
            opacity: sendP,
            transform: `scale(${0.6 + 0.4 * sendP})`,
          }}
        >
          {tr(brand.lang, 'send')}
        </div>
      </div>
      {scene.sub ? (
        <div
          style={{
            fontFamily: FONT_TEXT,
            fontWeight: 600,
            fontSize: 40,
            color: 'rgba(255,255,255,0.7)',
            textAlign: 'center',
            maxWidth: 860,
            opacity: ease(frame, 26, 10),
          }}
        >
          {scene.sub}
        </div>
      ) : null}
    </Stage>
  );
};
