import { useEffect } from 'react';
import Animated, { interpolate, useAnimatedStyle, useReducedMotion, useSharedValue, withTiming } from 'react-native-reanimated';
import { InboxSearchField } from '../inbox/InboxSearchField';
import { ResultsPanel } from './ResultsPanel';
import { SearchField } from './SearchField';

/** Opens search from the inbox. One shared value, progress, drives the transition. */
export function SearchTransition({ open, onOpen }: { open: boolean; onOpen: () => void }) {
  const reduceMotion = useReducedMotion();
  const progress = useSharedValue(0);

  useEffect(() => {
    progress.value = withTiming(open ? 1 : 0, { duration: reduceMotion ? 200 : 300 });
  }, [open, reduceMotion]);

  const inboxField = useAnimatedStyle(() => ({
    opacity: reduceMotion ? 1 - progress.value : interpolate(progress.value, [0, 0.1], [1, 0]),
    transform: [{ translateY: reduceMotion ? 0 : interpolate(progress.value, [0, 1], [0, -56]) }],
  }));
  const searchField = useAnimatedStyle(() => ({
    opacity: reduceMotion ? progress.value : interpolate(progress.value, [0, 0.1], [0, 1]),
    transform: [
      { translateY: reduceMotion ? 0 : interpolate(progress.value, [0, 1], [56, 0]) },
      { translateX: reduceMotion ? 0 : interpolate(progress.value, [0, 1], [12, 0]) },
    ],
  }));
  const results = useAnimatedStyle(() => ({ opacity: progress.value }));

  return (
    <>
      <Animated.View style={inboxField}><InboxSearchField onOpen={onOpen} /></Animated.View>
      {open && <Animated.View style={searchField}><SearchField /></Animated.View>}
      {open && <Animated.View style={results}><ResultsPanel /></Animated.View>}
    </>
  );
}
