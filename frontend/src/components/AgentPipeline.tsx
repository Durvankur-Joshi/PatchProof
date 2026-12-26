import { Card, CardContent } from "@/components/ui/card"
import type { Run } from "@/lib/api"

const AGENTS = [
  ["collector", "Reproduces the failure"],
  ["diagnoser", "AI finds the cause"],
  ["gatekeeper", "Enforces the rules"],
  ["repairer", "Fixes and proves"],
  ["publisher", "Writes the PR"],
]

export function AgentPipeline({ run }: { run: Run }) {
  return (
    <div className="grid grid-cols-2 gap-2 md:grid-cols-5">
      {AGENTS.map(([name, job]) => {
        const last = [...run.events].reverse().find((e) => e.agent === name)
        const active = run.active === name
        const state = active ? "Working" : last ? "Done" : "Waiting"
        return (
          <Card key={name} className={active ? "border-primary ring-2 ring-primary/40" : last ? "" : "opacity-50"}>
            <CardContent className="space-y-1 p-3">
              <p className="font-semibold capitalize">{name}</p>
              <p className="text-xs text-muted-foreground">{job}</p>
              <p className={`text-xs font-medium ${active ? "animate-pulse" : ""}`}>{state}</p>
            </CardContent>
          </Card>
        )
      })}
    </div>
  )
}
