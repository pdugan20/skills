import { seriesColors } from './palette';

export function LineChart({ series }: { series: { name: string; points: number[] }[] }) {
  return (
    <svg role="img" aria-label="Line chart">
      {series.map((s, index) => (
        <polyline key={s.name} stroke={seriesColors[index % seriesColors.length]} fill="none" points={s.points.map((y, x) => x * 10 + ',' + y).join(' ')} />
      ))}
    </svg>
  );
}
