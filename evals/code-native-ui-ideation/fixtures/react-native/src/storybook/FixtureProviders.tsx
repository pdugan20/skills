import { ConversationStoreProvider } from '../state/ConversationStore';
import { ThemeProvider } from '../theme/ThemeProvider';

/** Wraps a story in fresh providers. Changing key resets every store to its fixture. */
export function FixtureProviders({ conversationId, resetKey, children }: { conversationId: string; resetKey?: string; children: React.ReactNode }) {
  return (
    <ThemeProvider>
      <ConversationStoreProvider key={resetKey} fixture={conversationId}>
        {children}
      </ConversationStoreProvider>
    </ThemeProvider>
  );
}
