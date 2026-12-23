import { Dimensions } from 'react-native';

export type GradientStops = { colors: [string, string]; locations: [number, number] };
export type Rect = { x: number; y: number; width: number; height: number };

const TOP: [number, number, number] = [106, 91, 219];
const BOTTOM: [number, number, number] = [59, 139, 219];

/** The screen-wide gradient's color at a fraction of the window height. */
export function colorAt(fraction: number): string {
  const t = Math.min(1, Math.max(0, fraction));
  const [r, g, b] = TOP.map((top, index) => Math.round(top + (BOTTOM[index] - top) * t));
  return 'rgb(' + r + ', ' + g + ', ' + b + ')';
}

/** The full window's gradient, top to bottom. */
export const windowGradient: GradientStops = { colors: [colorAt(0), colorAt(1)], locations: [0, 1] };

/** The slice of the screen-wide gradient that a rect covers. Pure and cheap. */
export function gradientForWindowRect(rect: Rect): GradientStops {
  const screen = Dimensions.get('window').height;
  return { colors: [colorAt(rect.y / screen), colorAt((rect.y + rect.height) / screen)], locations: [0, 1] };
}
