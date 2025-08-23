"use client";

import React from "react";
import { Avatar } from "@/components/ui/Avatar";

export type Player = {
  id: string;
  name: string;
  rating: number;
  color?: string;
};

export function PlayerBadge({ player, size = "md" }: { player: Player; size?: "sm" | "md" | "lg" }) {
  const avatarSize = size === "sm" ? 28 : size === "lg" ? 56 : 40;
  return (
    <div className="flex items-center gap-3">
      <Avatar name={player.name} color={player.color} size={avatarSize} />
      <div className="flex flex-col leading-tight">
        <span className="font-medium text-sm sm:text-base">{player.name}</span>
        <span className="text-xs text-black/60 dark:text-white/60">Rating {player.rating}</span>
      </div>
    </div>
  );
}


