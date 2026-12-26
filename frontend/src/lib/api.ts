export type Event = { time: number; agent: string; message: string }
export type Run = {
  id: string; project: string; fixture: string; status: string; active: string; attempts: number
  events: Event[]; warnings: string[]; cause: string; diff: string; risk: number | null
  proof: string; before: string; after: string; note: string; pr_url: string
}
export type Overview = {
  runs: { id: string; project: string; status: string }[]
  requests: number; limit: number; stopped: boolean
}

const BASE = import.meta.env.VITE_API_URL ?? "http://localhost:8000"

export async function api<T>(path: string, token: string, body?: unknown): Promise<T> {
  const res = await fetch(BASE + path, {
    method: body === undefined ? "GET" : "POST",
    headers: { "X-Token": token, "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  })
  if (!res.ok) {
    const data = await res.json().catch(() => ({}))
    throw new Error(data.detail ?? `Request failed (${res.status})`)
  }
  return res.json()
}
