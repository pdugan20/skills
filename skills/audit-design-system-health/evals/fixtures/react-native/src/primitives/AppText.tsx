import { Text, TextProps } from 'react-native';
import { useTheme } from '../theme/useTheme';

export function AppText({ variant = 'body', style, ...props }: TextProps & { variant?: 'body' | 'caption' }) {
  const theme = useTheme();
  return <Text style={[theme.typography[variant], { color: theme.colors.text }, style]} {...props} />;
}
