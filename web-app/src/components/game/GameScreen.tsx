"use client";

import React from "react";
import { useGame } from "./GameContext";
import { GameHeader } from "./GameHeader";
import { GameWaitingScreen } from "./GameWaitingScreen";
import { QuestionDisplay } from "./QuestionDisplay";

export function GameScreen() {
  const { gameState, leaveGame } = useGame();

  const renderGameContent = () => {
    switch (gameState) {
      case "waiting":
        return <GameWaitingScreen />;
      case "starting":
        return (
          <div className="min-h-screen flex items-center justify-center pt-16">
            <div className="text-center">
              <h1 className="text-4xl font-bold mb-4">Game Starting!</h1>
              <div className="w-16 h-16 mx-auto border-4 border-green-500 border-t-transparent rounded-full animate-spin" />
              <p className="text-lg text-black/60 dark:text-white/60 mt-4">
                Get ready...
              </p>
            </div>
          </div>
        );
      case "playing":
        return <QuestionDisplay />;
      case "finished":
        return (
          <div className="min-h-screen flex items-center justify-center pt-16">
            <div className="text-center max-w-2xl px-6">
              <h1 className="text-4xl font-bold mb-8">Game Finished!</h1>
              <div className="mb-8">
                <h2 className="text-2xl font-semibold mb-4">Final Results</h2>
                {/* Results would be displayed here */}
              </div>
              <button
                onClick={leaveGame}
                className="h-12 px-8 rounded-xl bg-black text-white dark:bg-white dark:text-black hover:opacity-90 font-medium"
              >
                Back to Menu
              </button>
            </div>
          </div>
        );
      default:
        return null;
    }
  };

  return (
    <div className="min-h-screen bg-neutral-50 dark:bg-neutral-950">
      <GameHeader />
      {renderGameContent()}
    </div>
  );
}
