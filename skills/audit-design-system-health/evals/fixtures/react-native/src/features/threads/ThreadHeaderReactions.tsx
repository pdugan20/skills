import { Text, TouchableOpacity, View } from 'react-native';
import { useTheme } from '../../theme/useTheme';

/** Reaction totals in a thread header. */
export function ThreadHeaderReactions({ reactions, onToggle }: { reactions: { emoji: string; count: number; mine: boolean }[]; onToggle: (emoji: string) => void }) {
  const theme = useTheme();
  return (
    <View style={{ flexDirection: 'row', gap: theme.space.xs }}>
      {reactions.map((reaction) => (
        <TouchableOpacity key={reaction.emoji} onPress={() => onToggle(reaction.emoji)} accessibilityLabel={reaction.emoji + ', ' + reaction.count}>
          <Text style={{ fontSize: 13 }}>{reaction.emoji + ' ' + reaction.count}</Text>
        </TouchableOpacity>
      ))}
    </View>
  );
}
