"use client";

import React from "react";
import { useGame } from "./GameContext";
import { useAuth } from "../auth/AuthContext";

export function GameWaitingScreen() {
  const { gameState, players, timeRemaining, startGame } = useGame();
  const { user } = useAuth();

  if (gameState !== "waiting") {
    return null;
  }

  const canStartGame = players.length >= 2 && players.length <= 4;
  const isHost = players[0]?.id === user?.id;

  return (
    <div className="min-h-screen flex items-center justify-center px-6 pt-16">
      <div className="max-w-2xl w-full text-center">
        <h1 className="text-3xl sm:text-4xl font-semibold mb-8">Waiting for Game to Start</h1>
        
        {/* Countdown Timer */}
        <div className="mb-8">
          <div className="text-6xl font-mono font-bold text-black/80 dark:text-white/80 mb-4">
            {timeRemaining}
          </div>
          <p className="text-lg text-black/60 dark:text-white/60">
            {canStartGame 
              ? "Game will start automatically in"
              : "Need more players to start"
            }
          </p>
        </div>

        {/* Player List */}
        <div className="mb-8">
          <h2 className="text-xl font-medium mb-4">Players ({players.length}/4)</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 max-w-md mx-auto">
            {players.map((player) => (
              <div key={player.id} className="flex items-center gap-3 p-3 rounded-xl border border-black/[.08] dark:border-white/[.12] bg-white dark:bg-neutral-950">
                <div 
                  className="w-8 h-8 rounded-full flex items-center justify-center text-white font-semibold text-sm"
                  style={{ backgroundColor: player.color }}
                >
                  {player.name.charAt(0).toUpperCase()}
                </div>
                <div className="text-left">
                  <div className="font-medium">{player.name}</div>
                  <div className="text-xs text-black/60 dark:text-white/60">
                    Rating: {player.rating}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Start Game Button (only for host in room mode) */}
        {isHost && canStartGame && (
          <div className="space-y-4">
            <button
              onClick={startGame}
              className="h-12 px-8 rounded-xl bg-black text-white dark:bg-white dark:text-black hover:opacity-90 font-medium"
            >
              Start Game Now
            </button>
            <p className="text-sm text-black/60 dark:text-white/60">
              Or wait for auto-start in {timeRemaining} seconds
            </p>
          </div>
        )}

        {/* Status Messages */}
        {!canStartGame && (
          <div className="text-center">
            <p className="text-lg text-black/60 dark:text-white/60 mb-4">
              {players.length < 2 
                ? "Need at least 2 players to start"
                : "Maximum 4 players allowed"
              }
            </p>
            <div className="w-16 h-16 mx-auto border-4 border-orange-500 border-t-transparent rounded-full animate-spin" />
          </div>
        )}
      </div>
    </div>
  );
}
