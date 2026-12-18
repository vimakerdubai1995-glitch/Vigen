import {loadFont} from '@remotion/fonts';
import {staticFile} from 'remotion';

// Шрифты лежат в public/fonts, поэтому рендер не зависит от интернета.
export const FONT_TEXT = 'Inter';
export const FONT_DISPLAY = 'Inter Display';

const faces: {family: string; file: string; weight: string}[] = [
  {family: FONT_TEXT, file: 'Inter-Medium.otf', weight: '500'},
  {family: FONT_TEXT, file: 'Inter-SemiBold.otf', weight: '600'},
  {family: FONT_TEXT, file: 'Inter-Bold.otf', weight: '700'},
  {family: FONT_DISPLAY, file: 'InterDisplay-ExtraBold.otf', weight: '800'},
  {family: FONT_DISPLAY, file: 'InterDisplay-Black.otf', weight: '900'},
];

let loaded = false;
export const ensureFonts = () => {
  if (loaded) return;
  loaded = true;
  for (const f of faces) {
    loadFont({family: f.family, url: staticFile(`fonts/${f.file}`), weight: f.weight, format: 'opentype'});
  }
};
