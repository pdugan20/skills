import { View } from 'react-native';
import { AppText } from '../../primitives/AppText';
import { ReactionBar } from '../reactions/ReactionBar';
import type { Message } from '../../state/types';

export function MessageBubble({ message, onReact }: { message: Message; onReact: (emoji: string) => void }) {
  return (
    <View style={{ alignSelf: message.outgoing ? 'flex-end' : 'flex-start', maxWidth: '80%' }}>
      <AppText>{message.text}</AppText>
      <ReactionBar reactions={message.reactions} onReact={onReact} />
    </View>
  );
}
