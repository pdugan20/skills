import { render, screen } from '@testing-library/react-native';
import { ReactionSummary } from '../ReactionSummary';

test('announces the user\'s own reaction', () => {
  render(<ReactionSummary reactions={[{ emoji: '👍', count: 3, mine: true }]} onToggle={() => {}} />);
  expect(screen.getByLabelText('You reacted with 👍')).toBeTruthy();
});
