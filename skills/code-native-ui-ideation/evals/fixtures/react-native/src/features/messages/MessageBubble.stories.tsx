import { MessageBubble } from './MessageBubble';
import { FixtureProviders } from '../../storybook/FixtureProviders';
import { conversations } from '../../fixtures/conversations';

export default { title: 'Messages/MessageBubble', component: MessageBubble };

export const TeamThread = {
  render: () => (
    <FixtureProviders conversationId="team">
      {conversations.team.messages.map((message) => <MessageBubble key={message.id} message={message} onReact={() => {}} />)}
    </FixtureProviders>
  ),
};
