import {Easing, interpolate, spring} from 'remotion';

export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// Появление элемента с пружиной: 0 → 1, начиная с кадра `delay`.
export const pop = (frame: number, fps: number, delay = 0, damping = 14) =>
  spring({frame: frame - delay, fps, config: {damping, stiffness: 170, mass: 0.7}});

// Плавный переход 0 → 1 за `dur` кадров, начиная с `delay`.
export const ease = (frame: number, delay: number, dur: number) =>
  interpolate(frame, [delay, delay + dur], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});

// Вход/выход сцены: прозрачность и масштаб по краям Sequence.
export const sceneInOut = (frame: number, total: number) => {
  const enter = ease(frame, 0, 9);
  const exit = interpolate(frame, [total - 7, total], [0, 1], clamp);
  return {
    opacity: enter * (1 - exit),
    transform: `translateY(${(1 - enter) * 50}px) scale(${0.965 + 0.035 * enter + 0.04 * exit})`,
  };
};

// Слова, которые надо подсветить акцентом (сравнение без регистра и знаков препинания).
export const normalize = (s: string) => s.toLowerCase().replace(/[^\p{L}\p{N}$%+]/gu, '');

export const accentSet = (accent?: string[]) =>
  new Set((accent ?? []).flatMap((a) => a.split(/\s+/)).map(normalize).filter(Boolean));

export const formatNumber = (n: number, decimals = 0, lang = 'en') =>
  new Intl.NumberFormat(lang === 'ru' ? 'ru-RU' : 'en-US', {minimumFractionDigits: decimals, maximumFractionDigits: decimals}).format(n);

// Надписи, которые шаблон рисует сам (остальной текст приходит из сценария).
const STRINGS: Record<string, Record<string, string>> = {
  en: {comment: 'Comment', placeholder: 'Add a comment…', send: 'Post'},
  ru: {comment: 'Напиши в комментариях', placeholder: 'Комментарий…', send: 'Отправить'},
};
export const tr = (lang: string | undefined, key: string) => (STRINGS[lang ?? 'en'] ?? STRINGS.en)[key];
