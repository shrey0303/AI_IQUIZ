"use client";

import React from "react";
import { Player, PlayerBadge } from "@/components/ui/PlayerBadge";

export function MatchmakingBoard({ players }: { players: Player[] }) {
  const slots: Array<Player | null> = [null, null, null, null];
  for (let i = 0; i < Math.min(players.length, 4); i += 1) slots[i] = players[i];

  const [north, east, south, west] = slots;

  return (
    <div className="relative w-full max-w-xl aspect-square">
      <div className="absolute top-3 left-1/2 -translate-x-1/2">
        <div className="w-60 max-w-[70vw] rounded-2xl border border-dashed border-black/[.12] dark:border-white/[.16] bg-white dark:bg-neutral-950 p-3 flex items-center justify-center">
          {north ? <PlayerBadge player={north} /> : <span className="text-sm text-black/60 dark:text-white/60">Waiting (North)…</span>}
        </div>
      </div>
      <div className="absolute right-3 top-1/2 -translate-y-1/2">
        <div className="w-60 max-w-[70vw] rounded-2xl border border-dashed border-black/[.12] dark:border-white/[.16] bg-white dark:bg-neutral-950 p-3 flex items-center justify-center">
          {east ? <PlayerBadge player={east} /> : <span className="text-sm text-black/60 dark:text-white/60">Waiting (East)…</span>}
        </div>
      </div>
      <div className="absolute bottom-3 left-1/2 -translate-x-1/2">
        <div className="w-60 max-w-[70vw] rounded-2xl border border-dashed border-black/[.12] dark:border-white/[.16] bg-white dark:bg-neutral-950 p-3 flex items-center justify-center">
          {south ? <PlayerBadge player={south} /> : <span className="text-sm text-black/60 dark:text-white/60">Waiting (South)…</span>}
        </div>
      </div>
      <div className="absolute left-3 top-1/2 -translate-y-1/2">
        <div className="w-60 max-w-[70vw] rounded-2xl border border-dashed border-black/[.12] dark:border-white/[.16] bg-white dark:bg-neutral-950 p-3 flex items-center justify-center">
          {west ? <PlayerBadge player={west} /> : <span className="text-sm text-black/60 dark:text-white/60">Waiting (West)…</span>}
        </div>
      </div>
      <div className="absolute inset-0 flex items-center justify-center">
        <div className="text-xs text-black/60 dark:text-white/60">Connecting players…</div>
      </div>
    </div>
  );
}


