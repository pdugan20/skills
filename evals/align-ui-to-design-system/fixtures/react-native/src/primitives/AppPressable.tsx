import { Pressable, PressableProps } from 'react-native';

/** Shared pressable: standard pressed feedback and a minimum 44 point target. */
export function AppPressable({ style, ...props }: PressableProps) {
  return (
    <Pressable
      hitSlop={8}
      style={(state) => [{ opacity: state.pressed ? 0.6 : 1, minHeight: 44 }, typeof style === 'function' ? style(state) : style]}
      {...props}
    />
  );
}
