import { Text, View } from 'react-native';
import type { Summary } from './useAccountSummary';

export function AccountSummary({ summary }: { summary: Summary }) {
  return (
    <View style={{ height: 320, padding: 16, gap: 8 }}>
      <Text>{summary.plan}</Text>
      <Text>{summary.seats + ' seats'}</Text>
      <Text>{'Renews ' + summary.renewsOn}</Text>
    </View>
  );
}
