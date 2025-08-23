"use client";

import React, { createContext, useCallback, useContext, useMemo, useState } from "react";
import { Player } from "@/components/ui/PlayerBadge";
import { useAuth } from "@/components/auth/AuthContext";

type Lobby = {
  id: string;
  name: string;
  players: Player[];
  maxPlayers: number;
  isPrivate: boolean;
};

type LobbyContextValue = {
  currentLobby: Lobby | null;
  createLobby: (name: string, isPrivate?: boolean) => void;
  joinLobby: (lobbyId: string) => void;
  leaveLobby: () => void;
  addPlayer: (player: Player) => void;
  removePlayer: (playerId: string) => void;
  startMatchmaking: () => void;
  isInLobby: boolean;
};

const LobbyContext = createContext<LobbyContextValue | undefined>(undefined);

export function LobbyProvider({ children }: { children: React.ReactNode }) {
  const { user } = useAuth();
  const [currentLobby, setCurrentLobby] = useState<Lobby | null>(null);

  const createLobby = useCallback((name: string, isPrivate = false) => {
    if (!user) return;
    
    const lobby: Lobby = {
      id: "lobby_" + Math.random().toString(36).slice(2, 10),
      name,
      players: [{
        id: user.id,
        name: user.name,
        rating: user.rating,
        color: user.avatarColor,
      }],
      maxPlayers: 4,
      isPrivate,
    };
    setCurrentLobby(lobby);
  }, [user]);

  const joinLobby = useCallback((lobbyId: string) => {
    // In a real app, this would fetch lobby data from server
    console.log("Joining lobby:", lobbyId);
  }, []);

  const leaveLobby = useCallback(() => {
    setCurrentLobby(null);
  }, []);

  const addPlayer = useCallback((player: Player) => {
    if (!currentLobby) return;
    if (currentLobby.players.length >= currentLobby.maxPlayers) return;
    
    setCurrentLobby(prev => prev ? {
      ...prev,
      players: [...prev.players, player]
    } : null);
  }, [currentLobby]);

  const removePlayer = useCallback((playerId: string) => {
    if (!currentLobby) return;
    
    setCurrentLobby(prev => prev ? {
      ...prev,
      players: prev.players.filter(p => p.id !== playerId)
    } : null);
  }, [currentLobby]);

  const startMatchmaking = useCallback(() => {
    if (!currentLobby || currentLobby.players.length < 2) return;
    // In a real app, this would start matchmaking with the lobby
    console.log("Starting matchmaking with lobby:", currentLobby.id);
  }, [currentLobby]);

  const isInLobby = useMemo(() => currentLobby !== null, [currentLobby]);

  const value = useMemo(() => ({
    currentLobby,
    createLobby,
    joinLobby,
    leaveLobby,
    addPlayer,
    removePlayer,
    startMatchmaking,
    isInLobby,
  }), [currentLobby, createLobby, joinLobby, leaveLobby, addPlayer, removePlayer, startMatchmaking, isInLobby]);

  return <LobbyContext.Provider value={value}>{children}</LobbyContext.Provider>;
}

export function useLobby() {
  const ctx = useContext(LobbyContext);
  if (!ctx) throw new Error("useLobby must be used within LobbyProvider");
  return ctx;
}
