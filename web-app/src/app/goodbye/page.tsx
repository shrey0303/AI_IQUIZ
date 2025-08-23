"use client";

import React from "react";
import Link from "next/link";

export default function GoodbyePage() {
  return (
    <div className="min-h-screen flex items-center justify-center px-6">
      <div className="text-center max-w-md">
        <h1 className="text-3xl font-semibold mb-4">Thanks for playing!</h1>
        <p className="text-black/60 dark:text-white/60 mb-8">
          You&apos;ve quit the app. Come back anytime to continue your quiz journey!
        </p>
        <Link
          href="/"
          className="inline-block h-12 px-6 rounded-xl bg-black text-white dark:bg-white dark:text-black hover:opacity-90 font-medium"
        >
          Play Again
        </Link>
      </div>
    </div>
  );
}
