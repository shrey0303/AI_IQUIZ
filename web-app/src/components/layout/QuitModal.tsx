"use client";

import React from "react";
import { Modal } from "@/components/ui/Modal";
import { useRouter } from "next/navigation";
import { useAuth } from "@/components/auth/AuthContext";

export function QuitModal({ open, onClose }: { open: boolean; onClose: () => void }) {
  const router = useRouter();
  const { signOut } = useAuth();

  const handleQuitOnly = () => {
    onClose();
    router.push("/goodbye");
  };

  const handleQuitAndLogout = () => {
    signOut();
    onClose();
  };

  return (
    <Modal open={open} onClose={onClose}>
      <div className="flex flex-col gap-4">
        <h3 className="text-lg font-semibold">Do you want to quit?</h3>
        <p className="text-sm text-black/70 dark:text-white/70">You can quit the app or quit and log out. Logging out will require signing in again next time.</p>
        <div className="flex flex-col sm:flex-row gap-2 sm:justify-end">
          <button className="h-10 px-4 rounded-lg border border-black/[.08] dark:border-white/[.12] hover:bg-neutral-50 dark:hover:bg-neutral-900" onClick={handleQuitOnly}>Quit</button>
          <button className="h-10 px-4 rounded-lg bg-black text-white dark:bg-white dark:text-black hover:opacity-90" onClick={handleQuitAndLogout}>Quit and Log out</button>
        </div>
      </div>
    </Modal>
  );
}



