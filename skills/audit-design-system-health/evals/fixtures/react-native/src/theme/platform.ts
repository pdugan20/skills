import { Platform } from 'react-native';

/** Platform adapter. Android ripples need concrete colors with alpha, which the theme doesn't model. */
export const ripple = Platform.select({
  android: { color: 'rgba(59, 91, 219, 0.24)', borderless: false },
  default: undefined,
});
