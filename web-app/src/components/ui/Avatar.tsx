"use client";

import React from "react";

type AvatarProps = {
  name: string;
  color?: string;
  size?: number;
};

export function Avatar({ name, color = "#60A5FA", size = 40 }: AvatarProps) {
  const initial = (name || "?").trim().charAt(0).toUpperCase();
  const style: React.CSSProperties = {
    backgroundColor: color,
    width: size,
    height: size,
  };
  return (
    <div className="rounded-full flex items-center justify-center text-white font-semibold" style={style} aria-label={`avatar-${name}`}>
      {initial}
    </div>
  );
}


