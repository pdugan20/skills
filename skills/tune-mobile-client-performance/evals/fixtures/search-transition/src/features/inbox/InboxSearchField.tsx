import { Pressable, Text, View } from 'react-native';
import { Ionicons } from '@expo/vector-icons';

/** The search field in the inbox header. Tapping it opens search. */
export function InboxSearchField({ onOpen }: { onOpen: () => void }) {
  return (
    <Pressable onPress={onOpen} accessibilityRole="search">
      <View style={{ flexDirection: 'row', alignItems: 'center', height: 40, marginHorizontal: 16, paddingHorizontal: 12, borderRadius: 10, backgroundColor: '#eeeef0' }}>
        <Ionicons name="search" size={18} color="#6b6b70" />
        <Text style={{ marginLeft: 8, color: '#6b6b70' }}>Search</Text>
      </View>
    </Pressable>
  );
}
