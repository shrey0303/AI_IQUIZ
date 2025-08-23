"use client";

import React, { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/components/auth/AuthContext";
import { RoomCreatePanel } from "@/components/room/RoomCreatePanel";
import { Player } from "@/components/ui/PlayerBadge";

export default function CreateRoomPage() {
  const router = useRouter();
  const { user } = useAuth();
  const [players, setPlayers] = useState<Player[]>([]);

  const self: Player | null = useMemo(() => (user ? { id: user.id, name: user.name, rating: user.rating, color: user.avatarColor } : null), [user]);

  useEffect(() => {
    if (!self) return;
    setPlayers([self]);
  }, [self]);

  useEffect(() => {
    // simulate someone joining after a bit
    if (players.length >= 2) return;
    const t = setTimeout(() => {
      setPlayers((cur) => (
        cur.length >= 2
          ? cur
          : [
              ...cur,
              {
                id: "p_" + Math.random().toString(36).slice(2, 10),
                name: "Friend",
                rating: 1325,
                color: "#34D399",
              },
            ]
      ));
    }, 3500);
    return () => clearTimeout(t);
  }, [players.length]);

  const code = useMemo(() => Math.random().toString(36).slice(2, 8).toUpperCase(), []);
  const inviteUrl = typeof window !== "undefined" ? `${window.location.origin}/join/${code}` : `https://example.com/join/${code}`;

  const handleStartGame = () => {
    if (players.length >= 2 && players.length <= 4) {
      router.push("/game?mode=room");
    }
  };

  const handleLeaveRoom = () => {
    router.push("/");
  };

  const canStartGame = players.length >= 2 && players.length <= 4;

  return (
    <div className="px-6 py-10 sm:py-16 flex flex-col items-center">
      <div className="w-full max-w-xl flex flex-col items-center gap-6">
        <h1 className="text-2xl sm:text-3xl font-semibold">Create Room</h1>
        <RoomCreatePanel code={code} inviteUrl={inviteUrl} players={players} />
        
        {/* Game Control Buttons */}
        <div className="w-full flex gap-3">
          <button
            onClick={handleLeaveRoom}
            className="flex-1 h-12 rounded-xl border border-black/[.08] dark:border-white/[.12] hover:bg-neutral-50 dark:hover:bg-neutral-900 font-medium"
          >
            Leave Room
          </button>
          <button
            onClick={handleStartGame}
            disabled={!canStartGame}
            className="flex-1 h-12 rounded-xl bg-black text-white dark:bg-white dark:text-black hover:opacity-90 font-medium disabled:opacity-50"
          >
            Start Game
          </button>
        </div>

        {/* Status Messages */}
        {!canStartGame && (
          <div className="text-center">
            <p className="text-sm text-black/60 dark:text-white/60">
              {players.length < 2 
                ? "Need at least 2 players to start"
                : "Maximum 4 players allowed"
              }
            </p>
          </div>
        )}

        {canStartGame && (
          <div className="text-center">
            <p className="text-sm text-black/60 dark:text-white/60">
              Game will start automatically in 60 seconds if not started manually
            </p>
          </div>
        )}
      </div>
    </div>
  );
}


