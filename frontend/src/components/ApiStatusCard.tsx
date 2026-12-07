import { useEffect, useState } from "react"
import { apiFetch } from "../api/client"
import type { paths } from "../api/schema"
import { AppError } from "../errors/AppError"

type HealthResponse = paths["/health"]["get"]["responses"][200]["content"]["application/json"]

export function ApiStatusCard() {
  const [health, setHealth] = useState(false)
  const [loading, setIsLoading] = useState(true)
  const [error, setError] = useState("")

  useEffect(() => {
    async function checkHealth() {
      setIsLoading(true)

      try {
        const response = await apiFetch<HealthResponse>("/health", {
          method: "GET",
        })

        if (response.status === 200) setHealth(true)
      } catch (error) {
        error instanceof AppError
          ? setError(error.message)
          : setError("Não foi possível conectar a API - Verifique se está rodando")

        setHealth(false)
        setIsLoading(false)
      } finally {
        setIsLoading(false)
      }
    }
    void checkHealth()
  }, [])

  return (
    <div className="mt-10 flex max-w-sm items-center gap-4 rounded-2xl border border-stroke bg-white p-5 shadow-sm">
      <span className="grid size-10 shrink-0 place-items-center rounded-full bg-emerald-50">
        <span
          className={`size-2.5 rounded-full ${health ? "bg-green-400" : "bg-red-700"}`}
          aria-hidden="true"
        />
      </span>
      {loading ? (
        <div>
          <p>Carregando...</p>
        </div>
      ) : (
        <div>
          <p className="mb-1 text-xs font-medium uppercase tracking-wide text-muted">
            Status da API
          </p>
          {health ? (
            <p className="mb-0 text-base font-semibold text-emerald-700">Online</p>
          ) : (
            <div>
              <p className="mb-0 text-base font-semibold text-red-700">Offline</p>
              <p className="mb-0 mt-1 max-w-xs wrap-break-word text-xs leading-5 text-muted">
                Erro: {error}
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
