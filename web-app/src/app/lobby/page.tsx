"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { useLobby } from "@/components/lobby/LobbyContext";
import { useAuth } from "@/components/auth/AuthContext";
import { PlayerBadge } from "@/components/ui/PlayerBadge";

export default function LobbyPage() {
  const router = useRouter();
  const { currentLobby, createLobby, leaveLobby, startMatchmaking, isInLobby } = useLobby();
  const { user } = useAuth();
  const [lobbyName, setLobbyName] = useState("");
  const [showCreateForm, setShowCreateForm] = useState(false);

  const handleCreateLobby = () => {
    if (!lobbyName.trim()) return;
    createLobby(lobbyName.trim());
    setShowCreateForm(false);
    setLobbyName("");
  };

  const handleStartMatchmaking = () => {
    if (currentLobby && currentLobby.players.length >= 2) {
      startMatchmaking();
      router.push("/game?mode=room");
    }
  };

  const handleLeaveLobby = () => {
    leaveLobby();
  };

  if (!isInLobby) {
    return (
      <div className="px-6 py-10 sm:py-16">
        <div className="w-full max-w-2xl mx-auto text-center">
          <h1 className="text-2xl sm:text-3xl font-semibold mb-8">Lobby</h1>
          
          {!showCreateForm ? (
            <div className="space-y-4">
              <p className="text-black/60 dark:text-white/60">Create a lobby to team up with friends before matchmaking</p>
              <button
                onClick={() => setShowCreateForm(true)}
                className="h-12 px-6 rounded-xl bg-black text-white dark:bg-white dark:text-black hover:opacity-90 font-medium"
              >
                Create Lobby
              </button>
            </div>
          ) : (
            <div className="space-y-4">
              <input
                type="text"
                value={lobbyName}
                onChange={(e) => setLobbyName(e.target.value)}
                placeholder="Enter lobby name"
                className="w-full max-w-md h-12 px-4 rounded-xl border border-black/[.08] dark:border-white/[.12] bg-white dark:bg-neutral-950 focus:outline-none focus:ring-2 focus:ring-neutral-700"
              />
              <div className="flex gap-3 justify-center">
                <button
                  onClick={handleCreateLobby}
                  disabled={!lobbyName.trim()}
                  className="h-12 px-6 rounded-xl bg-black text-white dark:bg-white dark:text-black hover:opacity-90 font-medium disabled:opacity-50"
                >
                  Create
                </button>
                <button
                  onClick={() => setShowCreateForm(false)}
                  className="h-12 px-6 rounded-xl border border-black/[.08] dark:border-white/[.12] hover:bg-neutral-50 dark:hover:bg-neutral-900"
                >
                  Cancel
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    );
  }

  if (!currentLobby) return null;

  return (
    <div className="px-6 py-10 sm:py-16">
      <div className="w-full max-w-2xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <h1 className="text-2xl sm:text-3xl font-semibold">{currentLobby.name}</h1>
          <button
            onClick={handleLeaveLobby}
            className="h-9 px-3 rounded-lg border border-black/[.08] dark:border-white/[.12] hover:bg-neutral-50 dark:hover:bg-neutral-900"
          >
            Leave Lobby
          </button>
        </div>

        <div className="bg-white dark:bg-neutral-950 rounded-xl border border-black/[.08] dark:border-white/[.12] p-6 mb-6">
          <h2 className="text-lg font-medium mb-4">Players ({currentLobby.players.length}/{currentLobby.maxPlayers})</h2>
          
          {currentLobby.players.length === 0 ? (
            <p className="text-black/60 dark:text-white/60">No players in lobby yet</p>
          ) : (
            <div className="space-y-3">
              {currentLobby.players.map((player) => (
                <div key={player.id} className="flex items-center justify-between p-3 rounded-lg border border-black/[.08] dark:border-white/[.12] bg-neutral-50 dark:bg-neutral-900">
                  <PlayerBadge player={player} />
                  {player.id !== user?.id && (
                    <button className="text-xs text-red-500 hover:text-red-600">Remove</button>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="space-y-4">
          <button
            onClick={handleStartMatchmaking}
            disabled={currentLobby.players.length < 2}
            className="w-full h-12 rounded-xl bg-black text-white dark:bg-white dark:text-black hover:opacity-90 font-medium disabled:opacity-50"
          >
            Start Matchmaking ({currentLobby.players.length}/4)
          </button>
          
          <div className="text-center">
            <p className="text-sm text-black/60 dark:text-white/60">
              {currentLobby.players.length < 2 
                ? "Need at least 2 players to start matchmaking"
                : "Ready to find opponents!"
              }
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
