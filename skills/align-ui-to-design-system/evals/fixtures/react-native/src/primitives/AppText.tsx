import { Text, TextProps } from 'react-native';
import { useTheme } from '../theme/useTheme';

type Variant = 'body' | 'caption';

export function AppText({ variant = 'body', style, ...props }: TextProps & { variant?: Variant }) {
  const theme = useTheme();
  return <Text style={[theme.typography[variant], { color: theme.colors.text }, style]} {...props} />;
}
