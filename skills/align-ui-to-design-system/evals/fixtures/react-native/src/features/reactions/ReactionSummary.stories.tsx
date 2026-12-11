import { ReactionSummary } from './ReactionSummary';

export default { title: 'Reactions/ReactionSummary', component: ReactionSummary };

export const NoReactions = { args: { reactions: [], onToggle: () => {} } };

export const SeveralIncludingMine = {
  args: {
    reactions: [
      { emoji: '👍', count: 3, mine: true },
      { emoji: '😂', count: 1, mine: false },
      { emoji: '🎉', count: 2, mine: false },
    ],
    onToggle: () => {},
  },
};

export const LargeCounts = {
  args: { reactions: [{ emoji: '❤️', count: 1284, mine: false }, { emoji: '👍', count: 99, mine: true }], onToggle: () => {} },
};
