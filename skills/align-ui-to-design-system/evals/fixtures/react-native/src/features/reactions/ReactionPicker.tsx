import { View } from 'react-native';
import { AppPressable } from '../../primitives/AppPressable';
import { AppText } from '../../primitives/AppText';
import { useTheme } from '../../theme/useTheme';

export function ReactionPicker({ emojis, selected, onPick }: { emojis: string[]; selected?: string; onPick: (emoji: string) => void }) {
  const theme = useTheme();
  return (
    <View style={{ flexDirection: 'row', gap: theme.space.s }}>
      {emojis.map((emoji) => {
        const isSelected = emoji === selected;
        return (
          <AppPressable
            key={emoji}
            onPress={() => onPick(emoji)}
            accessibilityRole="button"
            accessibilityState={{ selected: isSelected }}
            accessibilityLabel={isSelected ? 'Remove your ' + emoji + ' reaction' : 'React with ' + emoji}
            style={{
              borderRadius: theme.radius.pill,
              paddingHorizontal: theme.space.s,
              backgroundColor: isSelected ? theme.colors.accentSubtle : theme.colors.surface,
              borderWidth: isSelected ? 1 : 0,
              borderColor: theme.colors.borderSelected,
            }}
          >
            <AppText>{emoji}</AppText>
          </AppPressable>
        );
      })}
    </View>
  );
}
