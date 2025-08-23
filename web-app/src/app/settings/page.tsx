"use client";

import React from "react";
import { useSettings } from "@/components/settings/SettingsContext";
import { useAuth } from "@/components/auth/AuthContext";
import type { MusicVolume } from "@/components/settings/SettingsContext";

export default function SettingsPage() {
  const { settings, updateTheme, updateMusicVolume, toggleSoundEffects, toggleNotifications } = useSettings();
  const { user, signOut } = useAuth();

  return (
    <div className="px-6 py-10 sm:py-16">
      <div className="w-full max-w-2xl mx-auto">
        <h1 className="text-2xl sm:text-3xl font-semibold mb-8">Settings</h1>
        
        <div className="space-y-8">
          {/* Account Section */}
          <div className="space-y-4">
            <h2 className="text-lg font-medium">Account</h2>
            <div className="bg-white dark:bg-neutral-950 rounded-xl border border-black/[.08] dark:border-white/[.12] p-4">
              <div className="flex items-center justify-between">
                <div>
                  <div className="font-medium">{user?.name}</div>
                  <div className="text-sm text-black/60 dark:text-white/60">Rating: {user?.rating}</div>
                </div>
                <button
                  onClick={signOut}
                  className="h-9 px-3 rounded-lg border border-black/[.08] dark:border-white/[.12] hover:bg-neutral-50 dark:hover:bg-neutral-900"
                >
                  Sign Out
                </button>
              </div>
            </div>
          </div>

          {/* Appearance Section */}
          <div className="space-y-4">
            <h2 className="text-lg font-medium">Appearance</h2>
            <div className="bg-white dark:bg-neutral-950 rounded-xl border border-black/[.08] dark:border-white/[.12] p-4 space-y-4">
              <div>
                <label className="block text-sm font-medium mb-2">Theme</label>
                <select
                  value={settings.theme}
                  onChange={(e) => updateTheme(e.target.value as "light" | "dark" | "auto")}
                  className="w-full h-10 px-3 rounded-lg border border-black/[.08] dark:border-white/[.12] bg-white dark:bg-neutral-950 focus:outline-none focus:ring-2 focus:ring-neutral-700"
                >
                  <option value="light">Light</option>
                  <option value="dark">Dark</option>
                  <option value="auto">Auto (System)</option>
                </select>
              </div>
            </div>
          </div>

          {/* Audio Section */}
          <div className="space-y-4">
            <h2 className="text-lg font-medium">Audio</h2>
            <div className="bg-white dark:bg-neutral-950 rounded-xl border border-black/[.08] dark:border-white/[.12] p-4 space-y-4">
              <div>
                <label className="block text-sm font-medium mb-2">Music Volume</label>
                <div className="flex items-center gap-2">
                  <input
                    type="range"
                    min="0"
                    max="100"
                    step="25"
                    value={settings.musicVolume}
                    onChange={(e) => updateMusicVolume(Number(e.target.value) as MusicVolume)}
                    className="flex-1"
                  />
                  <span className="text-sm w-12 text-right">{settings.musicVolume}%</span>
                </div>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">Sound Effects</span>
                <button
                  onClick={toggleSoundEffects}
                  className={`w-12 h-6 rounded-full transition-colors ${
                    settings.soundEffects ? "bg-black dark:bg-white" : "bg-neutral-200 dark:bg-neutral-700"
                  }`}
                >
                  <div className={`w-5 h-5 rounded-full bg-white dark:bg-black transition-transform ${
                    settings.soundEffects ? "translate-x-6" : "translate-x-0.5"
                  }`} />
                </button>
              </div>
            </div>
          </div>

          {/* Notifications Section */}
          <div className="space-y-4">
            <h2 className="text-lg font-medium">Notifications</h2>
            <div className="bg-white dark:bg-neutral-950 rounded-xl border border-black/[.08] dark:border-white/[.12] p-4">
              <div className="flex items-center justify-between">
                <span className="text-sm">Push Notifications</span>
                <button
                  onClick={toggleNotifications}
                  className={`w-12 h-6 rounded-full transition-colors ${
                    settings.notifications ? "bg-black dark:bg-white" : "bg-neutral-200 dark:bg-neutral-700"
                  }`}
                >
                  <div className={`w-5 h-5 rounded-full bg-white dark:bg-black transition-transform ${
                    settings.notifications ? "translate-x-6" : "translate-x-0.5"
                  }`} />
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
