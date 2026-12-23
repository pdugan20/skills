import { ReactionSummary } from './ReactionSummary';

export default { title: 'Reactions/ReactionSummary', component: ReactionSummary };

export const SeveralIncludingMine = {
  args: { reactions: [{ emoji: '👍', count: 3, mine: true }, { emoji: '🎉', count: 2, mine: false }], onToggle: () => {} },
};
