"use client";

import React from "react";
import { PlayerBadge, Player } from "@/components/ui/PlayerBadge";

type RoomCreatePanelProps = {
  code: string;
  inviteUrl: string;
  players: Player[];
};

export function RoomCreatePanel({ code, inviteUrl, players }: RoomCreatePanelProps) {
  const copy = async (text: string) => {
    try {
      await navigator.clipboard.writeText(text);
      alert("Copied to clipboard");
    } catch {
      alert("Copy failed");
    }
  };

  const share = async () => {
    try {
      if (navigator.share) {
        await navigator.share({ title: "Join my room", text: `Room code: ${code}`, url: inviteUrl });
      } else {
        await copy(inviteUrl);
      }
    } catch {
      // user cancelled
    }
  };

  return (
    <div className="w-full max-w-xl flex flex-col gap-4">
      <div className="flex flex-col gap-2">
        <label className="text-sm font-medium">Room code</label>
        <div className="flex items-center gap-2">
          <input readOnly value={code} className="flex-1 h-10 px-3 rounded-lg border border-black/[.08] dark:border-white/[.12] bg-white dark:bg-neutral-950" />
          <button className="h-10 px-3 rounded-lg border border-black/[.08] dark:border-white/[.12] hover:bg-neutral-50 dark:hover:bg-neutral-900" onClick={() => copy(code)}>Copy</button>
        </div>
      </div>

      <div className="flex flex-col gap-2">
        <label className="text-sm font-medium">Invite link</label>
        <div className="flex items-center gap-2">
          <input readOnly value={inviteUrl} className="flex-1 h-10 px-3 rounded-lg border border-black/[.08] dark:border-white/[.12] bg-white dark:bg-neutral-950" />
          <button className="h-10 px-3 rounded-lg border border-black/[.08] dark:border-white/[.12] hover:bg-neutral-50 dark:hover:bg-neutral-900" onClick={() => copy(inviteUrl)}>Copy</button>
          <button className="h-10 px-3 rounded-lg bg-black text-white dark:bg-white dark:text-black hover:opacity-90" onClick={share}>Share</button>
        </div>
      </div>

      <div className="mt-2">
        <h3 className="text-sm font-medium mb-2">Players</h3>
        <div className="flex flex-col gap-3">
          {players.length === 0 && (
            <div className="text-sm text-black/60 dark:text-white/60">Waiting for players to join…</div>
          )}
          {players.map((p) => (
            <div key={p.id} className="rounded-xl border border-black/[.08] dark:border-white/[.12] p-3 bg-white dark:bg-neutral-950">
              <PlayerBadge player={p} />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}


