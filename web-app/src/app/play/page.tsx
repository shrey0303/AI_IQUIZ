"use client";

import React, { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/components/auth/AuthContext";
import { MatchmakingBoard } from "@/components/play/MatchmakingBoard";
import { ConfirmModal } from "@/components/ui/ConfirmModal";
import { Player } from "@/components/ui/PlayerBadge";

export default function PlayOnlinePage() {
  const router = useRouter();
  const { user } = useAuth();
  const [players, setPlayers] = useState<Player[]>([]);
  const [elapsed, setElapsed] = useState<number>(0);
  const [showCancelModal, setShowCancelModal] = useState(false);

  const self: Player | null = useMemo(() => (user ? { id: user.id, name: user.name, rating: user.rating, color: user.avatarColor } : null), [user]);

  useEffect(() => {
    if (!self) return;
    setPlayers([self]);
  }, [self]);

  useEffect(() => {
    const timeInterval = setInterval(() => setElapsed((e) => e + 1), 1000);
    return () => clearInterval(timeInterval);
  }, []);

  useEffect(() => {
    if (!self) return;
    // Simulate players joining over time
    if (players.length >= 4) return;
    const joinTimeout = setTimeout(() => {
      const next: Player = {
        id: "p_" + Math.random().toString(36).slice(2, 10),
        name: ["Ava","Ben","Cara","Dan","Eli","Fae"][Math.floor(Math.random()*6)],
        rating: 1100 + Math.floor(Math.random() * 600),
        color: ["#F87171", "#60A5FA", "#34D399", "#FBBF24", "#A78BFA", "#F472B6"][Math.floor(Math.random()*6)],
      };
      setPlayers((cur) => (cur.length < 4 ? [...cur, next] : cur));
    }, 1200 + players.length * 1400);
    return () => clearTimeout(joinTimeout);
  }, [players.length, self]);

  // Auto-redirect when 4 players are found
  useEffect(() => {
    if (players.length === 4) {
      const timer = setTimeout(() => {
        router.push("/game?mode=online");
      }, 3000); // 3 second delay to show "Match found!"
      return () => clearTimeout(timer);
    }
  }, [players.length, router]);

  const handleCancel = () => {
    setShowCancelModal(true);
  };

  const confirmCancel = () => {
    // In a real app, this would send a penalty to the server
    console.log("Matchmaking cancelled - penalty applied");
    router.push("/");
  };

  const handleStartGame = () => {
    router.push("/game?mode=online");
  };

  const mmText = players.length < 4 ? "Looking for players…" : "Match found!";

  return (
    <>
      <div className="px-6 py-10 sm:py-16 flex flex-col items-center">
        <div className="w-full max-w-xl flex flex-col items-center gap-6">
          <h1 className="text-2xl sm:text-3xl font-semibold">Matchmaking</h1>
          <div className="text-sm text-black/60 dark:text-white/60">{mmText} • {elapsed}s</div>
          <MatchmakingBoard players={players} />
          <div className="flex gap-3">
            <button 
              className="h-10 px-4 rounded-lg border border-black/[.08] dark:border-white/[.12] hover:bg-neutral-50 dark:hover:bg-neutral-900"
              onClick={handleCancel}
            >
              Cancel
            </button>
            {players.length === 4 && (
              <button 
                className="h-10 px-4 rounded-lg bg-black text-white dark:bg-white dark:text-black hover:opacity-90"
                onClick={handleStartGame}
              >
                Start Game
              </button>
            )}
          </div>
          {players.length === 4 && (
            <p className="text-sm text-black/60 dark:text-white/60 text-center">
              Game will start automatically in 3 seconds...
            </p>
          )}
        </div>
      </div>

      <ConfirmModal
        open={showCancelModal}
        title="Cancel Matchmaking?"
        description="Canceling matchmaking may result in a penalty. This affects your matchmaking priority and could result in longer wait times. Are you sure you want to continue?"
        confirmText="Yes, Cancel"
        cancelText="Keep Searching"
        onConfirm={confirmCancel}
        onCancel={() => setShowCancelModal(false)}
      />
    </>
  );
}


