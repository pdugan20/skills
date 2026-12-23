import { View } from 'react-native';
import { AppPressable } from '../../primitives/AppPressable';
import { AppText } from '../../primitives/AppText';

export function MessageActionsSheet({ onReply, onCopy, onDelete }: { onReply: () => void; onCopy: () => void; onDelete: () => void }) {
  return (
    <View accessibilityViewIsModal>
      <AppPressable onPress={onReply} accessibilityRole="button"><AppText>Reply</AppText></AppPressable>
      <AppPressable onPress={onCopy} accessibilityRole="button"><AppText>Copy</AppText></AppPressable>
      <AppPressable onPress={onDelete} accessibilityRole="button"><AppText>Delete</AppText></AppPressable>
    </View>
  );
}
