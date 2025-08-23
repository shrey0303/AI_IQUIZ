"use client";

import React, { useState } from "react";
import { Modal } from "@/components/ui/Modal";
import { useAuth } from "@/components/auth/AuthContext";

export function AuthModal() {
  const { user, isLoading, signInGuest, signInGoogle } = useAuth();
  const [guestName, setGuestName] = useState<string>("");

  const open = !isLoading && !user;

  return (
    <Modal open={open}>
      <div className="flex flex-col gap-4">
        <h2 className="text-xl font-semibold tracking-tight">Sign in to continue</h2>
        <p className="text-sm text-black/60 dark:text-white/60">Choose how you want to join. You can continue as a guest or sign in with Google.</p>

        <div className="flex flex-col gap-2">
          <label className="text-sm font-medium">Display name (optional for guest)</label>
          <input
            value={guestName}
            onChange={(e) => setGuestName(e.target.value)}
            placeholder="e.g. Alex"
            className="w-full h-10 px-3 rounded-lg border border-black/[.08] dark:border-white/[.12] bg-white dark:bg-neutral-950 focus:outline-none focus:ring-2 focus:ring-neutral-700"
          />
          <button
            className="h-10 rounded-lg bg-black text-white dark:bg-white dark:text-black font-medium hover:opacity-90"
            onClick={() => signInGuest(guestName)}
          >
            Continue as Guest
          </button>
        </div>

        <div className="flex items-center gap-3">
          <div className="h-px bg-black/10 dark:bg-white/10 flex-1" />
          <span className="text-xs uppercase tracking-wide text-black/60 dark:text-white/60">or</span>
          <div className="h-px bg-black/10 dark:bg-white/10 flex-1" />
        </div>

        <button
          className="h-10 rounded-lg border border-black/[.08] dark:border-white/[.12] bg-white dark:bg-neutral-950 hover:bg-neutral-50 dark:hover:bg-neutral-900 font-medium"
          onClick={signInGoogle}
        >
          Continue with Google
        </button>

        <p className="text-xs text-black/50 dark:text-white/50">By continuing, you agree to our Terms and acknowledge our Privacy Policy.</p>
      </div>
    </Modal>
  );
}


