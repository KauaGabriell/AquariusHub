import { Link } from "react-router-dom"

export function SiteHeader() {
  return (
    <header className="flex min-h-16.5 items-center justify-between border-b border-stroke bg-white/80 px-5 sm:min-h-19 sm:px-[clamp(20px,6vw,88px)]">
      <Link
        className="inline-flex items-center gap-3 font-display text-[17px] font-bold tracking-[-.04em]"
        to="/"
      >
        <span
          className="grid size-8.5 place-items-center rounded-[11px] bg-forest text-white"
          aria-hidden="true"
        >
          A
        </span>
        <span>
          Aquarius<span className="font-medium text-muted">Hub</span>
        </span>
      </Link>
      <span className="text-xs text-muted max-[420px]:hidden">Organização compartilhada</span>
    </header>
  )
}
