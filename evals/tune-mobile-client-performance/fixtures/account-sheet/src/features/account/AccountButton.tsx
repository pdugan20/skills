import { Pressable, Text } from 'react-native';

export function AccountButton({ onOpen }: { onOpen: () => void }) {
  return (
    <Pressable onPress={onOpen} accessibilityRole="button">
      <Text>Account</Text>
    </Pressable>
  );
}
