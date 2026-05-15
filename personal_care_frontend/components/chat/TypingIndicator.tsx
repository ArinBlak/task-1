"use client";

import { motion } from "framer-motion";

const dots = [0, 1, 2];

export default function TypingIndicator() {
  return (
    <div className="flex items-center gap-1 py-0.5">
      {dots.map((i) => (
        <motion.span
          key={i}
          className="w-2 h-2 rounded-full bg-sage-400 block"
          animate={{ y: [0, -4, 0], opacity: [0.4, 1, 0.4] }}
          transition={{
            duration: 1.2,
            repeat: Infinity,
            delay: i * 0.18,
            ease: "easeInOut",
          }}
        />
      ))}
    </div>
  );
}
