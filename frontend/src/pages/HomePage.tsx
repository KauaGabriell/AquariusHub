import { ApiStatusCard } from "../components/ApiStatusCard"

export function HomePage() {
  return (
    <section className="mx-auto max-w-3xl py-10 sm:py-16">
      <p className="mb-3 text-sm font-semibold uppercase tracking-[.14em] text-forest">
        AquariusHub
      </p>
      <h1 className="mb-4 font-display text-4xl font-semibold tracking-[-.055em] sm:text-5xl">
        Seu espaço, em ordem.
      </h1>
      <p className="mb-0 max-w-xl text-base leading-relaxed text-muted">
        Organize atividades pessoais e compartilhadas em um só lugar.
      </p>
      <ApiStatusCard />
    </section>
  )
}
