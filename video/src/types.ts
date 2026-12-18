// Данные, которые pipeline/render.py передаёт в шаблон (props.json).
// Все времена — в секундах от начала ролика.

export type Word = {
  text: string;
  start: number;
  end: number;
  accent?: boolean;
  color?: string; // свой цвет слова (поле colors в сцене)
};

export type Brand = {
  name?: string;
  handle?: string;
  accent: string; // главный акцентный цвет (подсветка слов, цифр)
  accent2: string; // второй цвет (корпус джет-кара, свечение)
  bg: string; // фон
  lang?: string; // язык роликов: en | ru (надписи в шаблоне, формат чисел)
};

type Base = {
  start: number;
  end: number;
  kicker?: string; // маленькая надпись над сценой
  colors?: Record<string, string>; // цвет отдельных слов: {"red": "#E8322B"}
};

export type TitleScene = Base & {type: 'title'; text: string; accent?: string[]};
export type HeroScene = Base & {type: 'hero'; title?: string; subtitle?: string; accent?: string[]; color?: string};
export type CounterScene = Base & {
  type: 'counter';
  value: number;
  from?: number;
  max?: number; // если задан — рисуется дуга-спидометр
  prefix?: string;
  suffix?: string;
  label?: string;
  note?: string;
  decimals?: number;
};
export type CardScene = Base & {
  type: 'card';
  title: string;
  badge?: string;
  rows: {label: string; value: string; highlight?: boolean}[];
};
export type ChecklistScene = Base & {type: 'checklist'; title?: string; items: string[]};
export type CompareScene = Base & {
  type: 'compare';
  left: {title: string; items: string[]};
  right: {title: string; items: string[]};
};
export type MediaScene = Base & {
  type: 'clip' | 'image';
  src: string; // путь внутри public/ (render.py копирует туда файл)
  overlay?: string;
  startFrom?: number; // секунда исходника, с которой начать
  fit?: 'cover' | 'contain';
};
export type CtaScene = Base & {type: 'cta'; keyword: string; text?: string; sub?: string};

export type Scene =
  | TitleScene
  | HeroScene
  | CounterScene
  | CardScene
  | ChecklistScene
  | CompareScene
  | MediaScene
  | CtaScene;

export type ReelProps = {
  fps: number;
  duration: number;
  audio?: string;
  music?: string;
  musicVolume?: number;
  showProgress?: boolean;
  brand: Brand;
  scenes: Scene[];
  words: Word[];
};
