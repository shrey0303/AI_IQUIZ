"use client";

import React from "react";
import { useGame } from "./GameContext";

export function GameHeader() {
  const { gameTimeRemaining, timeRemaining, gameState, players } = useGame();

  const formatTime = (seconds: number) => {
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;
    return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
  };

  const getTimerText = () => {
    if (gameState === "waiting") {
      return `Game starts in ${timeRemaining}s`;
    }
    if (gameState === "playing") {
      return `Time remaining: ${formatTime(gameTimeRemaining)}`;
    }
    return "Game finished";
  };

  return (
    <div className="fixed top-0 left-0 right-0 z-50 bg-white/90 dark:bg-neutral-900/90 backdrop-blur border-b border-black/[.08] dark:border-white/[.12]">
      <div className="flex items-center justify-between h-16 px-4 sm:px-6">
        {/* Player Status */}
        <div className="flex items-center gap-3 overflow-x-auto">
          {players.map((player) => (
            <div key={player.id} className="flex items-center gap-2 min-w-0">
              <div 
                className="w-3 h-3 rounded-full"
                style={{ backgroundColor: player.color }}
              />
              <span className="text-sm font-medium truncate max-w-20">
                {player.name}
              </span>
              <span className="text-xs text-black/60 dark:text-white/60">
                {player.score}
              </span>
            </div>
          ))}
        </div>

        {/* Timer */}
        <div className="flex items-center gap-2">
          <div className="text-sm font-mono">
            {getTimerText()}
          </div>
          {gameState === "waiting" && (
            <div className="w-3 h-3 bg-orange-500 rounded-full animate-pulse" />
          )}
          {gameState === "playing" && (
            <div className="w-3 h-3 bg-green-500 rounded-full" />
          )}
        </div>
      </div>
    </div>
  );
}
