import { useCallback, useEffect, useState } from "react"
import { RunDetail } from "@/components/RunDetail"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Progress } from "@/components/ui/progress"
import { api, type Overview, type Run } from "@/lib/api"

function savedToken() {
  try { return localStorage.getItem("token") ?? "" } catch { return "" }
}

export default function App() {
  const [token, setToken] = useState(savedToken)
  const [overview, setOverview] = useState<Overview | null>(null)
  const [selected, setSelected] = useState("")
  const [run, setRun] = useState<Run | null>(null)
  const [repo, setRepo] = useState("")
  const [recorded, setRecorded] = useState(true)
  const [error, setError] = useState("")

  const refresh = useCallback(async () => {
    if (!token) return
    try {
      setOverview(await api<Overview>("/api/runs", token))
      if (selected) setRun(await api<Run>(`/api/runs/${selected}`, token))
      setError("")
    } catch (e) {
      setError((e as Error).message)
    }
  }, [token, selected])

  useEffect(() => {
    refresh()
    const timer = setInterval(refresh, 1500)
    return () => clearInterval(timer)
  }, [refresh])

  async function act(work: () => Promise<unknown>) {
    try { await work(); await refresh() } catch (e) { setError((e as Error).message) }
  }

  const start = (project: string) => act(async () => {
    const { id } = await api<{ id: string }>("/api/runs", token, { project, recorded })
    setRun(null)
    setSelected(id)
  })

  function changeToken(value: string) {
    setToken(value)
    try { localStorage.setItem("token", value) } catch { /* storage blocked */ }
  }

  return (
    <div className="min-h-screen bg-background text-foreground">
      <header className="flex flex-wrap items-center justify-between gap-3 border-b p-4">
        <div>
          <h1 className="text-xl font-bold">PatchProof</h1>
          <p className="text-sm text-muted-foreground">Five agents fix your build and check the fix</p>
        </div>
        <div className="flex items-center gap-3">
          {overview && (
            <div className="w-44 text-xs">
              AI requests today {overview.requests}/{overview.limit}
              <Progress value={Math.min(100, (overview.requests / overview.limit) * 100)} />
            </div>
          )}
          <Button
            variant={overview?.stopped ? "outline" : "destructive"}
            disabled={!token}
            onClick={() => act(() => api(overview?.stopped ? "/api/resume" : "/api/stop", token, {}))}
          >
            {overview?.stopped ? "Resume agents" : "Stop agents"}
          </Button>
        </div>
      </header>

      <main className="grid gap-4 p-4 md:grid-cols-[320px_1fr]">
        <aside className="space-y-4">
          <Card>
            <CardContent className="space-y-2 p-4">
              <Input type="password" placeholder="Access token" value={token} onChange={(e) => changeToken(e.target.value)} />
              <Button className="w-full" variant="outline" onClick={() => start("demo")}>Run demo bug</Button>
              <Button className="w-full" variant="outline" onClick={() => start("demo-refuse")}>Run trap demo</Button>
              <label className="flex gap-2 text-sm">
                <input type="checkbox" checked={recorded} onChange={(e) => setRecorded(e.target.checked)} />
                Use recorded AI answers for demos
              </label>
              <Input placeholder="https://github.com/owner/repo" value={repo} onChange={(e) => setRepo(e.target.value)} />
              <Button className="w-full" disabled={!repo} onClick={() => start(repo)}>Repair repo</Button>
              {error && <p role="alert" className="text-sm text-red-600">{error}</p>}
            </CardContent>
          </Card>
          <Card>
            <CardContent className="max-h-[50vh] space-y-1 overflow-auto p-2">
              {overview?.runs.map((r) => (
                <button
                  key={r.id}
                  onClick={() => { setRun(null); setSelected(r.id) }}
                  className={`block w-full rounded-md p-2 text-left text-sm hover:bg-muted ${selected === r.id ? "bg-muted" : ""}`}
                >
                  <span className="block truncate font-medium">{r.project}</span>
                  <span className="text-xs text-muted-foreground">{r.status} · {r.id}</span>
                </button>
              ))}
              {!overview?.runs.length && <p className="p-2 text-sm text-muted-foreground">No runs yet</p>}
            </CardContent>
          </Card>
        </aside>
        <section className="min-w-0">
          {run && run.id === selected ? <RunDetail run={run} /> : (
            <p className="text-muted-foreground">Enter your token, then start or pick a run.</p>
          )}
        </section>
      </main>
    </div>
  )
}
