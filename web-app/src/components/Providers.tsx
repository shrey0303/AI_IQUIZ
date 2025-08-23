"use client";

import React from "react";
import { AuthProvider } from "@/components/auth/AuthContext";
import { SettingsProvider } from "@/components/settings/SettingsContext";
import { LobbyProvider } from "@/components/lobby/LobbyContext";

export default function Providers({ children }: { children: React.ReactNode }) {
  return (
    <AuthProvider>
      <SettingsProvider>
        <LobbyProvider>
          {children}
        </LobbyProvider>
      </SettingsProvider>
    </AuthProvider>
  );
}


