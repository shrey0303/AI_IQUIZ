"use client";

import React from "react";
import { useAuth } from "./auth/AuthContext";
import { AuthModal } from "./auth/AuthModal";
import { AuthBackground } from "./auth/AuthBackground";
import { TopBar } from "./layout/TopBar";

export function AppShell({ children }: { children: React.ReactNode }) {
  const { user, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div className="min-h-screen w-full flex items-center justify-center text-sm text-black/60 dark:text-white/60">
        Loading…
      </div>
    );
  }

  if (!user) {
    return (
      <div className="relative min-h-screen">
        <AuthBackground />
        <AuthModal />
      </div>
    );
  }

  return (
    <>
      <TopBar />
      <div className="pt-14 min-h-screen">{children}</div>
    </>
  );
}


