import { Link } from "react-router-dom"

export function NotFoundPage() {
  return (
    <section className="mx-auto max-w-xl rounded-[18px] border border-stroke bg-white p-6 shadow-[0_12px_34px_rgba(37,61,52,0.045)]">
      <p className="mb-2 text-sm font-semibold uppercase tracking-[.14em] text-forest">404</p>
      <h1 className="mb-4 font-display text-3xl font-semibold tracking-[-.055em] sm:text-4xl">
        Página não encontrada
      </h1>
      <p className="mb-0 text-muted">Confira o endereço ou volte para o início.</p>
      <Link className="mt-4 inline-block text-sm font-semibold text-forest hover:underline" to="/">
        Ir para o início
      </Link>
    </section>
  )
}
