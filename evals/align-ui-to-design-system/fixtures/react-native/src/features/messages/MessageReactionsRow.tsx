import { View } from 'react-native';
import { AppPressable } from '../../primitives/AppPressable';
import { AppText } from '../../primitives/AppText';
import { useTheme } from '../../theme/useTheme';

/** Reactions under a message in a thread preview. */
export function MessageReactionsRow({ reactions }: { reactions: { emoji: string; count: number }[] }) {
  const theme = useTheme();
  return (
    <View style={{ flexDirection: 'row', gap: theme.space.xs }}>
      {reactions.map((reaction) => (
        <AppPressable
          key={reaction.emoji}
          accessibilityRole="button"
          accessibilityLabel={reaction.emoji + ', ' + reaction.count + ' reactions'}
          style={{ borderRadius: theme.radius.pill, paddingHorizontal: theme.space.s, backgroundColor: theme.colors.surface }}
        >
          <AppText variant="caption">{reaction.emoji + ' ' + reaction.count}</AppText>
        </AppPressable>
      ))}
    </View>
  );
}
