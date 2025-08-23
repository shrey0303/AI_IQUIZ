"use client";

import React from "react";
import { Modal } from "@/components/ui/Modal";

type ConfirmModalProps = {
  open: boolean;
  title: string;
  description?: string;
  confirmText?: string;
  cancelText?: string;
  onConfirm: () => void;
  onCancel: () => void;
};

export function ConfirmModal({ open, title, description, confirmText = "Confirm", cancelText = "Cancel", onConfirm, onCancel }: ConfirmModalProps) {
  return (
    <Modal open={open} onClose={onCancel}>
      <div className="flex flex-col gap-4">
        <h3 className="text-lg font-semibold">{title}</h3>
        {description && <p className="text-sm text-black/70 dark:text-white/70">{description}</p>}
        <div className="flex justify-end gap-2">
          <button className="h-9 px-3 rounded-lg border border-black/[.08] dark:border-white/[.12] hover:bg-neutral-50 dark:hover:bg-neutral-900" onClick={onCancel}>{cancelText}</button>
          <button className="h-9 px-3 rounded-lg bg-black text-white dark:bg-white dark:text-black hover:opacity-90" onClick={onConfirm}>{confirmText}</button>
        </div>
      </div>
    </Modal>
  );
}



