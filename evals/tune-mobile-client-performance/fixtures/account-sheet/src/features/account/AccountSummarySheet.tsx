import { ActivityIndicator, View } from 'react-native';
import { useAccountSummary } from './useAccountSummary';
import { AccountSummary } from './AccountSummary';

/** The sheet can't show anything useful until the summary arrives. */
export function AccountSummarySheet() {
  const summary = useAccountSummary();
  if (!summary) {
    return (
      <View style={{ height: 320, justifyContent: 'center' }}>
        <ActivityIndicator />
      </View>
    );
  }
  return <AccountSummary summary={summary} />;
}
