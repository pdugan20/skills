import { cva, type VariantProps } from 'class-variance-authority';

export const buttonVariants = cva(
  'inline-flex items-center rounded-md px-4 py-2 text-sm font-medium focus-visible:outline focus-visible:outline-2 focus-visible:outline-accent disabled:opacity-50',
  {
    variants: {
      variant: {
        default: 'bg-accent text-white hover:bg-accent/90',
        secondary: 'border border-border bg-surface text-text hover:bg-border/40',
        ghost: 'text-text hover:bg-border/40',
      },
    },
    defaultVariants: { variant: 'default' },
  },
);

export function Button({ variant, className, ...props }: React.ButtonHTMLAttributes<HTMLButtonElement> & VariantProps<typeof buttonVariants>) {
  return <button className={buttonVariants({ variant, className })} {...props} />;
}
