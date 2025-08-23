import Link from "next/link";

export default function Home() {
  return (
    <div className="px-6 py-10 sm:py-16 flex flex-col items-center">
      <div className="w-full max-w-xl flex flex-col gap-6">
        <h1 className="text-2xl sm:text-3xl font-semibold">Main Menu</h1>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <Link href="/play" className="rounded-2xl border border-black/[.08] dark:border-white/[.12] p-6 bg-white dark:bg-neutral-950 hover:bg-neutral-50 dark:hover:bg-neutral-900">
            <div className="text-lg font-medium mb-1">Play Online</div>
            <p className="text-sm text-black/60 dark:text-white/60">Quick match with players worldwide</p>
          </Link>
          <Link href="/lobby" className="rounded-2xl border border-black/[.08] dark:border-white/[.12] p-6 bg-white dark:bg-neutral-950 hover:bg-neutral-50 dark:hover:bg-neutral-900">
            <div className="text-lg font-medium mb-1">Lobby</div>
            <p className="text-sm text-black/60 dark:text-white/60">Team up with friends before playing</p>
          </Link>
          <Link href="/room/create" className="rounded-2xl border border-black/[.08] dark:border-white/[.12] p-6 bg-white dark:bg-neutral-950 hover:bg-neutral-50 dark:hover:bg-neutral-900">
            <div className="text-lg font-medium mb-1">Create Room</div>
            <p className="text-sm text-black/60 dark:text-white/60">Invite friends with a room code</p>
          </Link>
        </div>
      </div>
    </div>
  );
}
