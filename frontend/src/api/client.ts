import { AppError } from "../errors/AppError"

const API_URL = import.meta.env.VITE_API_BASE_URL

async function apiFetch<T>(
  path: string,
  options: RequestInit,
): Promise<{ status: number; data: T }> {
  let response: Response

  try {
    response = await fetch(`${API_URL}${path}`, options)
  } catch {
    throw new AppError("Erro de conexão", 0)
  }

  if (response.status === 401) {
    throw new AppError("Sessão Expirada", response.status)
  }

  if (!response.ok) {
    throw new AppError("Erro HTTP", response.status)
  }

  try {
    const data = (await response.json()) as T
    return {
      status: response.status,
      data,
    }
  } catch (error) {
    const message =
      error instanceof SyntaxError
        ? "A API retornou um JSON inválido"
        : "Não foi possível ler a resposta da API"

    throw new AppError(message, 0)
  }
}

export { apiFetch }
