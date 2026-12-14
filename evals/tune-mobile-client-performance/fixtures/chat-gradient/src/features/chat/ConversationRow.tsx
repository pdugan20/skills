import { Pressable, Text } from 'react-native';
import { useNavigation } from '@react-navigation/native';

export function ConversationRow({ threadId, title }: { threadId: string; title: string }) {
  const navigation = useNavigation();
  return (
    <Pressable onPress={() => navigation.navigate('Thread', { threadId })} accessibilityRole="button">
      <Text>{title}</Text>
    </Pressable>
  );
}
