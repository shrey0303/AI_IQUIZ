"use client";

import React from "react";

type ModalProps = {
  open: boolean;
  onClose?: () => void;
  children: React.ReactNode;
};

export function Modal({ open, onClose, children }: ModalProps) {
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      <div className="absolute inset-0 bg-black/50" onClick={onClose} />
      <div className="relative z-10 w-full max-w-md rounded-2xl bg-white dark:bg-neutral-900 p-6 shadow-xl border border-black/[.08] dark:border-white/[.12]">
        {children}
      </div>
    </div>
  );
}


