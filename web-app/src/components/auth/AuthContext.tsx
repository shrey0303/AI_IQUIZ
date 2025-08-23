"use client";

import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

export type AuthProviderType = "guest" | "google";

export type AuthUser = {
  id: string;
  name: string;
  rating: number;
  provider: AuthProviderType;
  avatarColor?: string;
};

type AuthContextValue = {
  user: AuthUser | null;
  isLoading: boolean;
  signInGuest: (name?: string) => void;
  signInGoogle: () => void;
  signOut: () => void;
};

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

const STORAGE_KEY = "aiiquiz_user";

function generateRandomColor(): string {
  const colors = ["#F87171", "#60A5FA", "#34D399", "#FBBF24", "#A78BFA", "#F472B6"];
  return colors[Math.floor(Math.random() * colors.length)];
}

function generateUserId(): string {
  return "usr_" + Math.random().toString(36).slice(2, 10);
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  useEffect(() => {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw) as AuthUser;
        setUser(parsed);
      }
    } catch {
      // ignore corrupted state
    } finally {
      setIsLoading(false);
    }
  }, []);

  const persist = useCallback((next: AuthUser | null) => {
    if (next) {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    } else {
      localStorage.removeItem(STORAGE_KEY);
    }
  }, []);

  const signInGuest = useCallback((name?: string) => {
    const guest: AuthUser = {
      id: generateUserId(),
      name: name?.trim() || "Guest",
      rating: 1200 + Math.floor(Math.random() * 200),
      provider: "guest",
      avatarColor: generateRandomColor(),
    };
    setUser(guest);
    persist(guest);
  }, [persist]);

  const signInGoogle = useCallback(() => {
    // Simulated Google sign-in for UI purposes
    const googleUser: AuthUser = {
      id: generateUserId(),
      name: "Google Player",
      rating: 1400 + Math.floor(Math.random() * 300),
      provider: "google",
      avatarColor: generateRandomColor(),
    };
    setUser(googleUser);
    persist(googleUser);
  }, [persist]);

  const signOut = useCallback(() => {
    setUser(null);
    persist(null);
  }, [persist]);

  const value = useMemo(() => ({ user, isLoading, signInGuest, signInGoogle, signOut }), [user, isLoading, signInGuest, signInGoogle, signOut]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}


