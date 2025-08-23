"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useAuth } from "@/components/auth/AuthContext";
import { QuitModal } from "@/components/layout/QuitModal";

export function TopBar() {
  const { user } = useAuth();
  const [showQuitModal, setShowQuitModal] = useState(false);

  return (
    <>
      <div className="fixed top-0 left-0 right-0 z-40 flex items-center justify-between h-14 px-4 sm:px-6 bg-white/60 dark:bg-neutral-900/60 backdrop-blur border-b border-black/[.06] dark:border-white/[.08]">
        <Link href="/" className="font-semibold">
          AI iQuiz
        </Link>
        <div className="flex items-center gap-2">
          <Link
            href="/settings"
            className="h-9 px-3 rounded-lg border border-black/[.08] dark:border-white/[.12] hover:bg-neutral-50 dark:hover:bg-neutral-900"
          >
            Settings
          </Link>
          <button
            onClick={() => setShowQuitModal(true)}
            className="h-9 px-3 rounded-lg bg-black text-white dark:bg-white dark:text-black hover:opacity-90"
          >
            Quit
          </button>
          {user && (
            <div className="hidden sm:flex items-center text-xs text-black/60 dark:text-white/60 ml-2">
              <span className="font-medium mr-1">{user.name}</span>
              <span>• {user.rating}</span>
            </div>
          )}
        </div>
      </div>
      <QuitModal open={showQuitModal} onClose={() => setShowQuitModal(false)} />
    </>
  );
}


