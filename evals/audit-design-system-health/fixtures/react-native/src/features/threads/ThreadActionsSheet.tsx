import { Text, TouchableWithoutFeedback, View } from 'react-native';

export function ThreadActionsSheet({ onMute, onLeave }: { onMute: () => void; onLeave: () => void }) {
  return (
    <View>
      <TouchableWithoutFeedback onPress={onLeave}><Text style={{ color: '#d92d20', fontSize: 16 }}>Leave thread</Text></TouchableWithoutFeedback>
      <TouchableWithoutFeedback onPress={onMute}><Text style={{ fontSize: 16 }}>Mute</Text></TouchableWithoutFeedback>
    </View>
  );
}
