"use client";

import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

export type Theme = "light" | "dark" | "auto";
export type MusicVolume = 0 | 25 | 50 | 75 | 100;

type Settings = {
  theme: Theme;
  musicVolume: MusicVolume;
  soundEffects: boolean;
  notifications: boolean;
};

type SettingsContextValue = {
  settings: Settings;
  updateTheme: (theme: Theme) => void;
  updateMusicVolume: (volume: MusicVolume) => void;
  toggleSoundEffects: () => void;
  toggleNotifications: () => void;
};

const SettingsContext = createContext<SettingsContextValue | undefined>(undefined);

const STORAGE_KEY = "aiiquiz_settings";

const defaultSettings: Settings = {
  theme: "auto",
  musicVolume: 50,
  soundEffects: true,
  notifications: true,
};

export function SettingsProvider({ children }: { children: React.ReactNode }) {
  const [settings, setSettings] = useState<Settings>(defaultSettings);

  useEffect(() => {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw) as Settings;
        setSettings({ ...defaultSettings, ...parsed });
      }
    } catch {
      // ignore corrupted state
    }
  }, []);

  const persist = useCallback((next: Settings) => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
  }, []);

  const updateTheme = useCallback((theme: Theme) => {
    const next = { ...settings, theme };
    setSettings(next);
    persist(next);
    
    // Apply theme to document
    if (theme === "dark" || (theme === "auto" && window.matchMedia("(prefers-color-scheme: dark)").matches)) {
      document.documentElement.classList.add("dark");
    } else {
      document.documentElement.classList.remove("dark");
    }
  }, [settings, persist]);

  const updateMusicVolume = useCallback((volume: MusicVolume) => {
    const next = { ...settings, musicVolume: volume };
    setSettings(next);
    persist(next);
  }, [settings, persist]);

  const toggleSoundEffects = useCallback(() => {
    const next = { ...settings, soundEffects: !settings.soundEffects };
    setSettings(next);
    persist(next);
  }, [settings, persist]);

  const toggleNotifications = useCallback(() => {
    const next = { ...settings, notifications: !settings.notifications };
    setSettings(next);
    persist(next);
  }, [settings, persist]);

  const value = useMemo(() => ({ settings, updateTheme, updateMusicVolume, toggleSoundEffects, toggleNotifications }), [settings, updateTheme, updateMusicVolume, toggleSoundEffects, toggleNotifications]);

  return <SettingsContext.Provider value={value}>{children}</SettingsContext.Provider>;
}

export function useSettings() {
  const ctx = useContext(SettingsContext);
  if (!ctx) throw new Error("useSettings must be used within SettingsProvider");
  return ctx;
}
