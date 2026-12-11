import { Text, TouchableOpacity, View } from 'react-native';
import { useTheme } from '../../theme/useTheme';

export type Reaction = { emoji: string; count: number; mine: boolean };

/** Reaction summary under a message. The user's own reaction is deliberately emphasized. */
export function ReactionSummary({ reactions, onToggle }: { reactions: Reaction[]; onToggle: (emoji: string) => void }) {
  const theme = useTheme();
  if (reactions.length === 0) return null;
  return (
    <View style={{ flexDirection: 'row', gap: theme.space.xs }}>
      {reactions.map((reaction) => (
        <TouchableOpacity
          key={reaction.emoji}
          onPress={() => onToggle(reaction.emoji)}
          accessibilityRole="button"
          accessibilityLabel={reaction.mine ? 'You reacted with ' + reaction.emoji : reaction.emoji}
          style={{
            borderRadius: theme.radius.pill,
            paddingHorizontal: theme.space.s,
            backgroundColor: reaction.mine ? theme.colors.accent : theme.colors.surface,
          }}
        >
          <Text style={{ fontSize: 13, color: reaction.mine ? '#ffffff' : theme.colors.text }}>
            {reaction.emoji + ' ' + reaction.count}
          </Text>
        </TouchableOpacity>
      ))}
    </View>
  );
}
