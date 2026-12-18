import React, {useMemo} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {pop} from './anim';
import {FONT_DISPLAY} from './fonts';
import {Brand, Word} from './types';

// Пословные субтитры: показываем короткие куски по 1–3 слова,
// уже произнесённые слова — белые, будущие — приглушённые, акцентные — цветом бренда.

const MAX_WORDS = 3;
const MAX_CHARS = 18;

const buildChunks = (words: Word[]): Word[][] => {
  const chunks: Word[][] = [];
  let cur: Word[] = [];
  for (const w of words) {
    const len = cur.reduce((a, x) => a + x.text.length + 1, 0) + w.text.length;
    const gap = cur.length ? w.start - cur[cur.length - 1].end : 0;
    if (cur.length && (cur.length >= MAX_WORDS || len > MAX_CHARS || gap > 0.35)) {
      chunks.push(cur);
      cur = [];
    }
    cur.push(w);
    if (/[.!?…:;,—]$/.test(w.text)) {
      chunks.push(cur);
      cur = [];
    }
  }
  if (cur.length) chunks.push(cur);
  return chunks;
};

export const Captions: React.FC<{words: Word[]; brand: Brand}> = ({words, brand}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const chunks = useMemo(() => buildChunks(words), [words]);

  const idx = chunks.findIndex((c, i) => {
    const from = c[0].start - 0.05;
    const next = chunks[i + 1];
    const last = c[c.length - 1];
    const to = next && next[0].start - last.end < 0.8 ? next[0].start - 0.05 : last.end + 0.45;
    return t >= from && t < to;
  });
  if (idx < 0) return null;
  const chunk = chunks[idx];
  const chunkIn = pop(frame, fps, Math.round(chunk[0].start * fps) - 2, 16);

  return (
    <div
      style={{
        position: 'absolute',
        left: 60,
        right: 60,
        top: 1390,
        display: 'flex',
        justifyContent: 'center',
      }}
    >
      <div
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'center',
          gap: '0 20px',
          padding: '16px 30px',
          borderRadius: 22,
          background: 'rgba(8,10,14,0.72)',
          border: '1.5px solid rgba(255,255,255,0.08)',
          boxShadow: '0 18px 50px rgba(0,0,0,0.45)',
          transform: `scale(${0.85 + 0.15 * chunkIn})`,
          opacity: chunkIn,
        }}
      >
        {chunk.map((w, i) => {
          const spoken = t >= w.start - 0.03;
          const current = spoken && (t < w.end || i === chunk.length - 1 || t < chunk[i + 1].start);
          const p = pop(frame, fps, Math.round(w.start * fps) - 1, 12);
          const tint = w.color ?? (w.accent ? brand.accent : undefined);
          const color = !spoken ? 'rgba(255,255,255,0.36)' : tint ?? '#ffffff';
          return (
            <span
              key={i}
              style={{
                fontFamily: FONT_DISPLAY,
                fontWeight: 800,
                fontSize: 66,
                lineHeight: 1.18,
                letterSpacing: 0.5,
                textTransform: 'uppercase',
                color,
                display: 'inline-block',
                transform: current ? `scale(${1 + 0.07 * p - 0.07 * Math.max(0, p - 1)})` : undefined,
                textShadow: tint && spoken ? `0 0 28px ${tint}88` : '0 2px 10px rgba(0,0,0,0.5)',
              }}
            >
              {w.text.replace(/[,.;:…]+$/, '')}
            </span>
          );
        })}
      </div>
    </div>
  );
};
