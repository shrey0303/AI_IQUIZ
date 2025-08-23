"use client";

import React, { useState } from "react";
import { useGame } from "./GameContext";

export function QuestionDisplay() {
  const { currentQuestion, answerQuestion, nextQuestion, gameState } = useGame();
  const [userAnswer, setUserAnswer] = useState("");
  const [isAnswered, setIsAnswered] = useState(false);

  if (!currentQuestion || gameState !== "playing") {
    return null;
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (userAnswer.trim()) {
      answerQuestion(userAnswer.trim());
      setIsAnswered(true);
      setUserAnswer("");
    }
  };

  const handleNext = () => {
    nextQuestion();
    setIsAnswered(false);
  };

  const renderAnswerInput = () => {
    switch (currentQuestion.type) {
      case "multiple_choice":
        return (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {currentQuestion.options?.map((option, index) => (
              <button
                key={index}
                onClick={() => {
                  setUserAnswer(option);
                  answerQuestion(option);
                  setIsAnswered(true);
                }}
                disabled={isAnswered}
                className="p-4 rounded-xl border border-black/[.08] dark:border-white/[.12] bg-white dark:bg-neutral-950 hover:bg-neutral-50 dark:hover:bg-neutral-900 disabled:opacity-50 text-left"
              >
                {option}
              </button>
            ))}
          </div>
        );

      case "text":
        return (
          <form onSubmit={handleSubmit} className="space-y-4">
            <input
              type="text"
              value={userAnswer}
              onChange={(e) => setUserAnswer(e.target.value)}
              placeholder="Type your answer..."
              disabled={isAnswered}
              className="w-full h-12 px-4 rounded-xl border border-black/[.08] dark:border-white/[.12] bg-white dark:bg-neutral-950 focus:outline-none focus:ring-2 focus:ring-neutral-700 disabled:opacity-50"
            />
            <button
              type="submit"
              disabled={!userAnswer.trim() || isAnswered}
              className="w-full h-12 rounded-xl bg-black text-white dark:bg-white dark:text-black hover:opacity-90 disabled:opacity-50"
            >
              Submit Answer
            </button>
          </form>
        );

      case "drawing":
        return (
          <div className="space-y-4">
            <div className="w-full h-64 border-2 border-dashed border-black/[.12] dark:border-white/[.16] rounded-xl bg-white dark:bg-neutral-950 flex items-center justify-center">
              <div className="text-center">
                <div className="text-2xl mb-2">🎨</div>
                <p className="text-sm text-black/60 dark:text-white/60">
                  Drawing functionality would be implemented here
                </p>
                <p className="text-xs text-black/40 dark:text-white/40 mt-1">
                  For now, type your answer below
                </p>
              </div>
            </div>
            <form onSubmit={handleSubmit} className="space-y-4">
              <input
                type="text"
                value={userAnswer}
                onChange={(e) => setUserAnswer(e.target.value)}
                placeholder="Describe what you drew..."
                disabled={isAnswered}
                className="w-full h-12 px-4 rounded-xl border border-black/[.08] dark:border-white/[.12] bg-white dark:bg-neutral-950 focus:outline-none focus:ring-2 focus:ring-neutral-700 disabled:opacity-50"
              />
              <button
                type="submit"
                disabled={!userAnswer.trim() || isAnswered}
                className="w-full h-12 rounded-xl bg-black text-white dark:bg-white dark:text-black hover:opacity-90 disabled:opacity-50"
              >
                Submit Drawing
              </button>
            </form>
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-6 py-8">
      <div className="text-center mb-8">
        <h2 className="text-2xl sm:text-3xl font-semibold mb-4">
          Question {currentQuestion.id}
        </h2>
        <p className="text-lg text-black/80 dark:text-white/80">
          {currentQuestion.text}
        </p>
      </div>

      <div className="mb-8">
        {renderAnswerInput()}
      </div>

      {isAnswered && (
        <div className="text-center">
          <button
            onClick={handleNext}
            className="h-12 px-6 rounded-xl bg-black text-white dark:bg-white dark:text-black hover:opacity-90"
          >
            Next Question
          </button>
        </div>
      )}
    </div>
  );
}
