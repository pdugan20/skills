'use client';
import { usePathname, useRouter, useSearchParams } from 'next/navigation';

/** Development-only switch that stores the chosen variant in a URL parameter. Renders nothing in production. */
export function useVariant<T extends string>(param: string, options: readonly T[]): T {
  const value = useSearchParams().get(param);
  return (options as readonly string[]).includes(value ?? '') ? (value as T) : options[0];
}

export function VariantPicker({ param, options }: { param: string; options: readonly string[] }) {
  const router = useRouter();
  const pathname = usePathname();
  const current = useSearchParams().get(param) ?? options[0];
  if (process.env.NODE_ENV === 'production') return null;
  return (
    <select aria-label={'Variant for ' + param} value={current} onChange={(event) => router.replace(pathname + '?' + param + '=' + event.target.value)}>
      {options.map((option) => <option key={option}>{option}</option>)}
    </select>
  );
}
