import * as Haptics from 'expo-haptics';
import { Platform, View } from 'react-native';
import { AppPressable } from '../../primitives/AppPressable';
import { AppText } from '../../primitives/AppText';

/** Long-press picker. Haptics fire on iOS only, by design. */
export function ReactionPicker({ emojis, onPick }: { emojis: string[]; onPick: (emoji: string) => void }) {
  return (
    <View style={{ flexDirection: 'row' }}>
      {emojis.map((emoji) => (
        <AppPressable
          key={emoji}
          onLongPress={() => {
            if (Platform.OS === 'ios') Haptics.selectionAsync();
            onPick(emoji);
          }}
          accessibilityRole="button"
          accessibilityHint="Long press to react"
          accessibilityLabel={'React with ' + emoji}
        >
          <AppText>{emoji}</AppText>
        </AppPressable>
      ))}
    </View>
  );
}
