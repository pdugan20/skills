import { useEffect, useState } from 'react';
import { api } from '../../api/client';

export type Summary = { plan: string; seats: number; renewsOn: string };

export function useAccountSummary(): Summary | null {
  const [summary, setSummary] = useState<Summary | null>(null);
  useEffect(() => {
    let active = true;
    api.get<Summary>('/v1/account/summary').then((result) => active && setSummary(result));
    return () => {
      active = false;
    };
  }, []);
  return summary;
}
