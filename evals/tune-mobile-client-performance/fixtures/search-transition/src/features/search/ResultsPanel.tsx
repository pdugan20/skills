import { useMemo } from 'react';
import { FlatList, Text } from 'react-native';
import { useConversations } from '../../state/useConversations';
import { buildSearchIndex } from './buildSearchIndex';

/** Recent searches and suggestions. Builds a search index over every conversation when it mounts. */
export function ResultsPanel() {
  const conversations = useConversations();
  const index = useMemo(() => buildSearchIndex(conversations), [conversations]);
  return <FlatList data={index.suggestions} keyExtractor={(item) => item.id} renderItem={({ item }) => <Text>{item.title}</Text>} />;
}
