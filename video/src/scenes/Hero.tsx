import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {ease} from '../anim';
import {FONT_TEXT} from '../fonts';
import {Brand, HeroScene} from '../types';
import {PopText, Stage} from './common';

// Стилизованный джет-кар (свой рисунок, без чужих логотипов) на анимированной воде.

const W = 1000;
const H = 420;
const WATER_Y = 268;

// Линия волны (для обводки) и замкнутая форма воды под ней (для заливки).
const waveLine = (y0: number, amp: number, len: number, phase: number) => {
  let d = `M -400 ${(y0 + amp * Math.sin((-400 / len) * Math.PI * 2 + phase)).toFixed(1)}`;
  for (let x = -380; x <= W + 400; x += 20) {
    d += ` L ${x} ${(y0 + amp * Math.sin((x / len) * Math.PI * 2 + phase)).toFixed(1)}`;
  }
  return d;
};
const wave = (y0: number, amp: number, len: number, phase: number) =>
  `${waveLine(y0, amp, len, phase)} L ${W + 400} ${H} L -400 ${H} Z`;

const rand = (i: number) => {
  const s = Math.sin(i * 12.9898) * 43758.5453;
  return s - Math.floor(s);
};

export const JetCar: React.FC<{brand: Brand; t: number; frame: number; color?: string}> = ({brand, t, frame, color}) => {
  const body = color ?? brand.accent2;
  const bob = Math.sin(t * 2.2) * 6;
  const pitch = Math.sin(t * 2.2 + 0.9) * 1.1;
  const spray = Array.from({length: 46}, (_, i) => {
    const life = 26;
    const age = (frame + i * 7) % life;
    const k = age / life;
    const r = rand(i);
    return {
      x: 96 - age * (8 + r * 6) - r * 30,
      y: WATER_Y - 4 - Math.sin(k * Math.PI) * (26 + r * 46),
      rad: (3 + r * 7) * (1 - k * 0.6),
      o: (1 - k) * 0.9,
    };
  });
  const streaks = Array.from({length: 9}, (_, i) => {
    const r = rand(i + 100);
    const speed = 18 + r * 14;
    const x = W - ((frame * speed + r * 2000) % (W + 400));
    return {x, y: WATER_Y + 20 + r * 120, len: 80 + r * 160, o: 0.15 + r * 0.25};
  });

  return (
    <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{overflow: 'visible'}}>
      <defs>
        <linearGradient id="shine" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#fff" stopOpacity={0.45} />
          <stop offset="0.45" stopColor="#fff" stopOpacity={0} />
          <stop offset="1" stopColor="#000" stopOpacity={0.45} />
        </linearGradient>
        <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#38506e" />
          <stop offset="1" stopColor="#0a1018" />
        </linearGradient>
        <linearGradient id="seaBack" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={brand.accent} stopOpacity={0.22} />
          <stop offset="1" stopColor={brand.accent} stopOpacity={0} />
        </linearGradient>
        <linearGradient id="sea" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={brand.accent} stopOpacity={0.55} />
          <stop offset="0.3" stopColor="#0b3a5a" stopOpacity={0.88} />
          <stop offset="1" stopColor="#04121e" stopOpacity={0} />
        </linearGradient>
      </defs>

      {/* вода за машиной */}
      <path d={wave(WATER_Y - 6, 5, 260, -t * 5)} fill="url(#seaBack)" />

      {/* джет-кар */}
      <g transform={`translate(0 ${bob}) rotate(${pitch} 500 250)`}>
        <ellipse cx={520} cy={WATER_Y + 4} rx={470} ry={16} fill="#000" opacity={0.45} />
        <path d="M 92 276 L 922 274 C 900 300 846 314 770 318 L 150 318 C 118 316 98 300 92 276 Z" fill="#15161b" />
        <path d="M 96 194 L 90 166 Q 90 160 98 160 L 176 158 Q 182 158 180 165 L 172 188 Z" fill="#111" />
        <path
          d="M 70 270 L 76 214 Q 80 196 102 193 L 300 188 C 352 184 392 134 470 125 C 545 117 605 130 662 172 C 726 193 818 202 882 213 C 928 222 956 238 960 254 C 961 265 948 272 922 274 L 92 276 Z"
          fill={body}
        />
        <path
          d="M 70 270 L 76 214 Q 80 196 102 193 L 300 188 C 352 184 392 134 470 125 C 545 117 605 130 662 172 C 726 193 818 202 882 213 C 928 222 956 238 960 254 C 961 265 948 272 922 274 L 92 276 Z"
          fill="url(#shine)"
        />
        <path d="M 404 180 C 434 146 482 134 540 133 C 588 134 618 148 646 176 C 600 178 470 180 404 180 Z" fill="url(#glass)" />
        <path d="M 430 168 C 460 148 500 141 540 140" stroke="#fff" strokeOpacity={0.35} strokeWidth={4} fill="none" />
        <path d="M 524 133 L 516 180" stroke={body} strokeWidth={9} />
        <path d="M 300 236 C 380 220 470 220 566 240 C 470 232 382 233 312 248 Z" fill="#000" opacity={0.38} />
        <path d="M 110 206 C 300 199 600 197 900 223" stroke="#fff" strokeOpacity={0.35} strokeWidth={3} fill="none" />
        <path d="M 642 176 L 668 167 L 675 178 L 650 185 Z" fill="#111" />
        <path
          d="M 858 216 L 930 232 Q 936 236 928 240 L 856 226 Z"
          fill="#fff"
          style={{filter: 'drop-shadow(0 0 14px #fff) drop-shadow(0 0 30px #bfe9ff)'}}
        />
        <path d="M 76 218 L 88 216 L 86 238 L 74 240 Z" fill="#ff2a2a" style={{filter: 'drop-shadow(0 0 12px #ff2a2a)'}} />
      </g>

      {/* брызги за кормой */}
      {spray.map((s, i) => (
        <circle key={i} cx={s.x} cy={s.y} r={s.rad} fill="#e9f8ff" opacity={s.o} />
      ))}

      {/* вода перед машиной (закрывает корпус ниже ватерлинии) */}
      <path d={wave(WATER_Y + 2, 7, 220, -t * 6)} fill="url(#sea)" />
      {streaks.map((s, i) => (
        <line key={i} x1={s.x} y1={s.y} x2={s.x + s.len} y2={s.y} stroke="#e9f8ff" strokeOpacity={s.o * (1 - (s.y - WATER_Y) / 160)} strokeWidth={3} strokeLinecap="round" />
      ))}
      <path d={waveLine(WATER_Y + 4, 4, 140, -t * 8 + 1)} fill="none" stroke="#e9f8ff" strokeOpacity={0.55} strokeWidth={3} />
    </svg>
  );
};

export const Hero: React.FC<{scene: HeroScene; brand: Brand}> = ({scene, brand}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const carIn = ease(frame, 0, 18);
  const look = scene.color ? {...brand, accent: scene.color} : brand;
  return (
    <Stage kicker={scene.kicker} brand={brand}>
      {scene.title ? <PopText text={scene.title} accent={scene.accent} brand={look} size={104} /> : null}
      <div style={{transform: `translateX(${(1 - carIn) * -700}px)`, marginTop: 30}}>
        <JetCar brand={brand} t={t} frame={frame} color={scene.color} />
      </div>
      {scene.subtitle ? (
        <div
          style={{
            fontFamily: FONT_TEXT,
            fontWeight: 700,
            fontSize: 46,
            color: 'rgba(255,255,255,0.8)',
            textAlign: 'center',
            maxWidth: 880,
            opacity: ease(frame, 14, 10),
          }}
        >
          {scene.subtitle}
        </div>
      ) : null}
    </Stage>
  );
};
