"use client";

import React from "react";

export function AuthBackground() {
  return (
    <div className="absolute inset-0 overflow-hidden">
      <div className="absolute inset-0 bg-gradient-to-br from-purple-500/30 via-indigo-500/20 to-cyan-500/30 blur-2xl" />
      <div className="absolute inset-0">
        <div className="animate-float-slow absolute -top-10 -left-10 w-48 h-48 rounded-3xl bg-white/10 dark:bg-black/10 backdrop-blur-xl border border-white/20 rotate-6" />
        <div className="animate-float-medium absolute top-1/3 -right-8 w-40 h-40 rounded-full bg-white/10 dark:bg-black/10 backdrop-blur-xl border border-white/20" />
        <div className="animate-float-fast absolute bottom-10 left-1/4 w-56 h-32 rounded-3xl bg-white/10 dark:bg-black/10 backdrop-blur-xl border border-white/20 -rotate-3" />
      </div>
      <div className="absolute inset-0 flex items-center justify-center p-6">
        <div className="max-w-md w-full text-center">
          <h1 className="text-3xl sm:text-4xl font-semibold mb-2">Welcome to AI iQuiz</h1>
          <p className="text-sm text-black/70 dark:text-white/70">Sign in to team up with friends or play online. Smooth, fast, and competitive.</p>
        </div>
      </div>
      <style jsx>{`
        @keyframes floatA { 0% { transform: translateY(0) } 50% { transform: translateY(-12px) } 100% { transform: translateY(0) } }
        @keyframes floatB { 0% { transform: translateY(0) } 50% { transform: translateY(-20px) } 100% { transform: translateY(0) } }
        @keyframes floatC { 0% { transform: translateY(0) } 50% { transform: translateY(-10px) } 100% { transform: translateY(0) } }
        .animate-float-slow { animation: floatA 10s ease-in-out infinite; }
        .animate-float-medium { animation: floatB 8s ease-in-out infinite; }
        .animate-float-fast { animation: floatC 6s ease-in-out infinite; }
      `}</style>
    </div>
  );
}


