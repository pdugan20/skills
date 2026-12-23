import { TextInput, View } from 'react-native';
import { Ionicons } from '@expo/vector-icons';

/** The search screen's own field, styled separately from the inbox field. */
export function SearchField() {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', height: 40, marginHorizontal: 12, paddingHorizontal: 12, borderRadius: 12, backgroundColor: '#eeeef0' }}>
      <Ionicons name="search-outline" size={18} color="#6b6b70" />
      <TextInput autoFocus placeholder="Search" style={{ flex: 1, marginLeft: 8 }} />
      <Ionicons name="mic-outline" size={18} color="#6b6b70" />
    </View>
  );
}
