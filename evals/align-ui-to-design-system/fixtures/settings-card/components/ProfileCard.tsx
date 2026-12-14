import { Card } from './Card';
import { tokens } from '../theme/tokens';

export function ProfileCard({ name }: { name: string }) {
  return (
    <Card>
      <h2 style={{ ...tokens.type.title, marginBottom: tokens.space.s, color: tokens.color.text }}>{name}</h2>
    </Card>
  );
}
