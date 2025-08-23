"use client";

import React from "react";
import { useSearchParams } from "next/navigation";
import { useAuth } from "@/components/auth/AuthContext";
import { useLobby } from "@/components/lobby/LobbyContext";
import { GameProvider } from "@/components/game/GameContext";
import { GameScreen } from "@/components/game/GameScreen";
import { Player } from "@/components/ui/PlayerBadge";

export default function GamePage() {
  const searchParams = useSearchParams();
  const { user } = useAuth();
  const { currentLobby } = useLobby();
  const gameMode = searchParams.get("mode") as "online" | "room" || "online";

  if (!user) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-semibold mb-4">Authentication Required</h1>
          <p className="text-black/60 dark:text-white/60">Please sign in to play.</p>
        </div>
      </div>
    );
  }

  // Get initial players based on game mode
  const getInitialPlayers = (): Player[] => {
    if (gameMode === "room" && currentLobby) {
      return currentLobby.players;
    } else if (gameMode === "online") {
      // For online mode, simulate players joining
      return [
        {
          id: user.id,
          name: user.name,
          rating: user.rating,
          color: user.avatarColor,
        },
        // Add some simulated players for demo
        {
          id: "p1",
          name: "Player 1",
          rating: 1250,
          color: "#F87171",
        },
        {
          id: "p2",
          name: "Player 2",
          rating: 1180,
          color: "#60A5FA",
        },
        {
          id: "p3",
          name: "Player 3",
          rating: 1320,
          color: "#34D399",
        },
      ];
    }
    return [];
  };

  const initialPlayers = getInitialPlayers();

  if (initialPlayers.length === 0) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-semibold mb-4">No Players Found</h1>
          <p className="text-black/60 dark:text-white/60">
            {gameMode === "room" 
              ? "No players in the lobby. Please wait for players to join."
              : "Unable to find players for online matchmaking."
            }
          </p>
        </div>
      </div>
    );
  }

  return (
    <GameProvider initialPlayers={initialPlayers}>
      <GameScreen />
    </GameProvider>
  );
}
