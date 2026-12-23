import { useRef, useState } from 'react';
import { Text, View } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { gradientForWindowRect, type GradientStops } from './screenGradient';

/** Outgoing bubbles share one screen-space gradient, so each bubble's colors depend on where it sits on screen. */
export function OutgoingBubble({ text }: { text: string }) {
  const ref = useRef<View>(null);
  const [stops, setStops] = useState<GradientStops | null>(null);

  return (
    <View
      ref={ref}
      onLayout={() => ref.current?.measureInWindow((x, y, width, height) => setStops(gradientForWindowRect({ x, y, width, height })))}
      style={{ alignSelf: 'flex-end', borderRadius: 18, overflow: 'hidden' }}
    >
      {stops ? <LinearGradient colors={stops.colors} locations={stops.locations} style={{ padding: 12 }}><Text style={{ color: 'white' }}>{text}</Text></LinearGradient> : <View style={{ padding: 12, backgroundColor: '#3b5bdb' }}><Text style={{ color: 'white' }}>{text}</Text></View>}
    </View>
  );
}
