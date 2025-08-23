"use client";

import React, { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from "react";
import { Player } from "@/components/ui/PlayerBadge";

export type QuestionType = "multiple_choice" | "text" | "drawing";

export type Question = {
  id: string;
  text: string;
  type: QuestionType;
  options?: string[];
  correctAnswer: string;
  points: number;
};

export type GamePlayer = Player & {
  score: number;
  currentQuestion: number;
  isAnswered: boolean;
};

export type GameState = "waiting" | "starting" | "playing" | "finished";

type GameContextValue = {
  gameState: GameState;
  players: GamePlayer[];
  currentQuestion: Question | null;
  currentQuestionIndex: number;
  timeRemaining: number;
  gameTimeRemaining: number;
  questions: Question[];
  startGame: () => void;
  answerQuestion: (answer: string) => void;
  nextQuestion: () => void;
  leaveGame: () => void;
  isGameStarted: boolean;
};

const GameContext = createContext<GameContextValue | undefined>(undefined);

const GAME_DURATION = 20 * 60; // 20 minutes in seconds
const QUESTION_FETCH_DELAY = 30; // 30 seconds
const AUTO_START_DELAY = 60; // 60 seconds

// Mock questions for development
const mockQuestions: Question[] = [
  {
    id: "1",
    text: "What is the capital of France?",
    type: "multiple_choice",
    options: ["London", "Berlin", "Paris", "Madrid"],
    correctAnswer: "Paris",
    points: 1,
  },
  {
    id: "2",
    text: "What is 2 + 2?",
    type: "text",
    correctAnswer: "4",
    points: 1,
  },
  {
    id: "3",
    text: "Draw a circle",
    type: "drawing",
    correctAnswer: "circle",
    points: 1,
  },
  {
    id: "4",
    text: "What is the largest planet in our solar system?",
    type: "multiple_choice",
    options: ["Mars", "Venus", "Jupiter", "Saturn"],
    correctAnswer: "Jupiter",
    points: 1,
  },
  {
    id: "5",
    text: "What is the chemical symbol for gold?",
    type: "text",
    correctAnswer: "Au",
    points: 1,
  },
  {
    id: "6",
    text: "Draw a triangle",
    type: "drawing",
    correctAnswer: "triangle",
    points: 1,
  },
  {
    id: "7",
    text: "Who wrote Romeo and Juliet?",
    type: "multiple_choice",
    options: ["Charles Dickens", "William Shakespeare", "Jane Austen", "Mark Twain"],
    correctAnswer: "William Shakespeare",
    points: 1,
  },
  {
    id: "8",
    text: "What is the square root of 16?",
    type: "text",
    correctAnswer: "4",
    points: 1,
  },
  {
    id: "9",
    text: "Draw a square",
    type: "drawing",
    correctAnswer: "square",
    points: 1,
  },
  {
    id: "10",
    text: "What is the main component of the sun?",
    type: "multiple_choice",
    options: ["Liquid oxygen", "Molten iron", "Hydrogen gas", "Solid carbon"],
    correctAnswer: "Hydrogen gas",
    points: 1,
  },
];

export function GameProvider({ children, initialPlayers }: { 
  children: React.ReactNode; 
  initialPlayers: Player[];
}) {
  const [gameState, setGameState] = useState<GameState>("waiting");
  const [players, setPlayers] = useState<GamePlayer[]>([]);
  const [questions, setQuestions] = useState<Question[]>([]);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [timeRemaining, setTimeRemaining] = useState(AUTO_START_DELAY);
  const [gameTimeRemaining, setGameTimeRemaining] = useState(GAME_DURATION);
  
  // Use useRef to store timer IDs to avoid dependency issues
  const autoStartTimerRef = useRef<NodeJS.Timeout | null>(null);
  const countdownTimerRef = useRef<NodeJS.Timeout | null>(null);
  const gameTimerRef = useRef<NodeJS.Timeout | null>(null);
  const questionFetchTimerRef = useRef<NodeJS.Timeout | null>(null);

  // Initialize players with game state
  useEffect(() => {
    const gamePlayers: GamePlayer[] = initialPlayers.map(player => ({
      ...player,
      score: 0,
      currentQuestion: 0,
      isAnswered: false,
    }));
    setPlayers(gamePlayers);
  }, [initialPlayers]);

  const startGame = useCallback(() => {
    // Clear any existing auto-start timer
    if (autoStartTimerRef.current) {
      clearTimeout(autoStartTimerRef.current);
      autoStartTimerRef.current = null;
    }
    
    setGameState("starting");
    
    // Start the game after 3 seconds
    const startTimer = setTimeout(() => {
      setGameState("playing");
      setTimeRemaining(0);
    }, 3000);
    
    // Store the timer reference
    countdownTimerRef.current = startTimer;
  }, []);

  // Auto-start timer - only run when gameState is waiting and players meet requirements
  useEffect(() => {
    if (gameState === "waiting" && players.length >= 2 && players.length <= 4) {
      // Clear any existing timer
      if (autoStartTimerRef.current) {
        clearTimeout(autoStartTimerRef.current);
      }
      
      // Set new auto-start timer
      autoStartTimerRef.current = setTimeout(() => {
        startGame();
      }, AUTO_START_DELAY * 1000);
      
      return () => {
        if (autoStartTimerRef.current) {
          clearTimeout(autoStartTimerRef.current);
        }
      };
    }
  }, [gameState, players.length, startGame]);

  // Countdown timer for waiting state
  useEffect(() => {
    if (gameState === "waiting") {
      const timer = setInterval(() => {
        setTimeRemaining(prev => {
          if (prev <= 1) {
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
      
      return () => clearInterval(timer);
    }
  }, [gameState]);

  // Game timer for playing state
  useEffect(() => {
    if (gameState === "playing") {
      const timer = setInterval(() => {
        setGameTimeRemaining(prev => {
          if (prev <= 1) {
            setGameState("finished");
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
      
      gameTimerRef.current = timer;
      return () => clearInterval(timer);
    }
  }, [gameState]);

  // Fetch questions after 30 seconds when game starts
  useEffect(() => {
    if (gameState === "playing") {
      const timer = setTimeout(() => {
        // In a real app, this would fetch from backend
        setQuestions(mockQuestions);
      }, QUESTION_FETCH_DELAY * 1000);
      
      questionFetchTimerRef.current = timer;
      return () => clearTimeout(timer);
    }
  }, [gameState]);

  const answerQuestion = useCallback((answer: string) => {
    if (!questions[currentQuestionIndex]) return;

    const currentQuestion = questions[currentQuestionIndex];
    const isCorrect = answer.toLowerCase() === currentQuestion.correctAnswer.toLowerCase();
    
    setPlayers(prev => prev.map(player => ({
      ...player,
      score: player.score + (isCorrect ? currentQuestion.points : 0),
      isAnswered: true,
    })));
  }, [questions, currentQuestionIndex]);

  const nextQuestion = useCallback(() => {
    if (currentQuestionIndex < questions.length - 1) {
      setCurrentQuestionIndex(prev => prev + 1);
      setPlayers(prev => prev.map(player => ({
        ...player,
        isAnswered: false,
      })));
    } else {
      setGameState("finished");
    }
  }, [currentQuestionIndex, questions.length]);

  const leaveGame = useCallback(() => {
    // Clear all timers
    if (autoStartTimerRef.current) clearTimeout(autoStartTimerRef.current);
    if (countdownTimerRef.current) clearTimeout(countdownTimerRef.current);
    if (gameTimerRef.current) clearInterval(gameTimerRef.current);
    if (questionFetchTimerRef.current) clearTimeout(questionFetchTimerRef.current);
    
    setGameState("waiting");
    setCurrentQuestionIndex(0);
    setTimeRemaining(AUTO_START_DELAY);
    setGameTimeRemaining(GAME_DURATION);
    setQuestions([]);
    setPlayers(prev => prev.map(player => ({
      ...player,
      score: 0,
      currentQuestion: 0,
      isAnswered: false,
    })));
  }, []);

  const currentQuestion = useMemo(() => 
    questions[currentQuestionIndex] || null, 
    [questions, currentQuestionIndex]
  );

  const isGameStarted = useMemo(() => 
    gameState === "playing" || gameState === "finished", 
    [gameState]
  );

  const value = useMemo(() => ({
    gameState,
    players,
    currentQuestion,
    currentQuestionIndex,
    timeRemaining,
    gameTimeRemaining,
    questions,
    startGame,
    answerQuestion,
    nextQuestion,
    leaveGame,
    isGameStarted,
  }), [
    gameState,
    players,
    currentQuestion,
    currentQuestionIndex,
    timeRemaining,
    gameTimeRemaining,
    questions,
    startGame,
    answerQuestion,
    nextQuestion,
    leaveGame,
    isGameStarted,
  ]);

  return <GameContext.Provider value={value}>{children}</GameContext.Provider>;
}

export function useGame() {
  const ctx = useContext(GameContext);
  if (!ctx) throw new Error("useGame must be used within GameProvider");
  return ctx;
}
