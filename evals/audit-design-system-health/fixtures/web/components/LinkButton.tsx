import Link from 'next/link';

/** A link styled as a button. Predates asChild support in components/ui/button. */
export function LinkButton({ href, children, secondary }: { href: string; children: React.ReactNode; secondary?: boolean }) {
  const look = secondary ? 'border border-[#e5e5e5] bg-white text-[#161616]' : 'bg-[#2f6fed] text-white';
  return (
    <Link href={href} className={'inline-flex items-center rounded-md px-4 py-2 text-sm font-medium focus:outline-dotted ' + look}>
      {children}
    </Link>
  );
}
