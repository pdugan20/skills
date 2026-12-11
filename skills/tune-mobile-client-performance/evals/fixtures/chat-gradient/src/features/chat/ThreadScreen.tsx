import { FlatList } from 'react-native';
import { useThreadMessages } from '../../state/useThreadMessages';
import { OutgoingBubble } from './OutgoingBubble';

export function ThreadScreen({ route }: { route: { params: { threadId: string } } }) {
  const messages = useThreadMessages(route.params.threadId);
  return (
    <FlatList
      inverted
      data={messages}
      keyExtractor={(message) => message.id}
      renderItem={({ item }) => <OutgoingBubble text={item.text} />}
    />
  );
}
