// Blocks raw hex colors in component style objects. Runs in CI as npm run lint:ui.
import { readFileSync } from 'node:fs';
import { globSync } from 'glob';

const offenders = [];
for (const file of globSync('components/**/*.tsx', { ignore: 'components/charts/**' })) {
  const source = readFileSync(file, 'utf8');
  if (/style=\{\{[^}]*#[0-9a-fA-F]{3,6}/.test(source)) offenders.push(file);
}
if (offenders.length) {
  console.error('Raw hex in style objects:\n' + offenders.join('\n'));
  process.exit(1);
}
