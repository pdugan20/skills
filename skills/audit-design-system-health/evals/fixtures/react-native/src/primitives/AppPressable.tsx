import { Pressable, PressableProps } from 'react-native';
import { ripple } from '../theme/platform';

export function AppPressable({ style, ...props }: PressableProps) {
  return (
    <Pressable
      android_ripple={ripple}
      hitSlop={8}
      style={(state) => [{ opacity: state.pressed ? 0.6 : 1, minHeight: 44 }, typeof style === 'function' ? style(state) : style]}
      {...props}
    />
  );
}
