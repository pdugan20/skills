'use client';
import { motion } from 'motion/react';

/** Brand call to action on the home hero. Its gradient and entrance motion come from the brand guidelines. */
export function HeroCta({ href }: { href: string }) {
  return (
    <motion.a
      href={href}
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="inline-flex rounded-full bg-gradient-to-r from-[#ff7a59] to-[#ffb347] px-6 py-3 font-semibold text-white"
    >
      Start a project
    </motion.a>
  );
}
