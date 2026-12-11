import { View } from 'react-native';
import { AppPressable } from '../../primitives/AppPressable';
import { AppText } from '../../primitives/AppText';

/** Current reaction affordance: a row of counts under the bubble. */
export function ReactionBar({ reactions, onReact }: { reactions: { emoji: string; count: number; mine: boolean }[]; onReact: (emoji: string) => void }) {
  return (
    <View style={{ flexDirection: 'row' }}>
      {reactions.map((reaction) => (
        <AppPressable key={reaction.emoji} onPress={() => onReact(reaction.emoji)} accessibilityLabel={reaction.emoji + ', ' + reaction.count}>
          <AppText variant="caption">{reaction.emoji + ' ' + reaction.count}</AppText>
        </AppPressable>
      ))}
    </View>
  );
}
