import { AgentPipeline } from "@/components/AgentPipeline"
import { Badge } from "@/components/ui/badge"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import type { Run } from "@/lib/api"

const Code = ({ children }: { children: React.ReactNode }) => (
  <pre className="max-h-96 overflow-auto rounded-lg border p-3 text-xs">{children}</pre>
)

function Diff({ text }: { text: string }) {
  if (!text) return <Code>No change yet</Code>
  return (
    <Code>
      {text.split("\n").map((line, i) => (
        <div key={i} className={line.startsWith("+") ? "text-green-600" : line.startsWith("-") ? "text-red-600" : ""}>
          {line || " "}
        </div>
      ))}
    </Code>
  )
}

export function RunDetail({ run }: { run: Run }) {
  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-2">
        <h2 className="text-lg font-semibold break-all">{run.project}</h2>
        <Badge variant={["error", "killed", "stopped"].includes(run.status) ? "destructive" : "secondary"}>
          {run.status}
        </Badge>
        {run.fixture && <Badge variant="outline">Recorded AI answers</Badge>}
        {run.risk !== null && <Badge variant="outline">Risk {run.risk}/100</Badge>}
        {run.pr_url.startsWith("https://") && (
          <a className="text-sm underline" href={run.pr_url} target="_blank" rel="noreferrer">Review pull request</a>
        )}
      </div>
      <AgentPipeline run={run} />
      {run.warnings.map((w) => (
        <p key={w} className="rounded-lg border border-amber-500 p-2 text-sm">{w}</p>
      ))}
      {run.cause && <p className="text-sm"><b>Cause:</b> {run.cause}</p>}
      {run.proof && <p className="text-sm"><b>Proof:</b> {run.proof}</p>}
      <Tabs defaultValue="timeline">
        <TabsList>
          <TabsTrigger value="timeline">Timeline</TabsTrigger>
          <TabsTrigger value="diff">Code change</TabsTrigger>
          <TabsTrigger value="tests">Tests</TabsTrigger>
          <TabsTrigger value="note">Report</TabsTrigger>
        </TabsList>
        <TabsContent value="timeline">
          <ol className="divide-y rounded-lg border text-sm">
            {run.events.map((e, i) => (
              <li key={i} className="flex gap-3 p-2">
                <span className="w-24 shrink-0 font-mono text-xs text-muted-foreground">{e.agent}</span>
                <span className="break-all">{e.message}</span>
              </li>
            ))}
          </ol>
        </TabsContent>
        <TabsContent value="diff"><Diff text={run.diff} /></TabsContent>
        <TabsContent value="tests" className="space-y-2">
          <p className="text-sm font-medium">Before</p><Code>{run.before || "Not run yet"}</Code>
          <p className="text-sm font-medium">After</p><Code>{run.after || "Not run yet"}</Code>
        </TabsContent>
        <TabsContent value="note"><Code>{run.note || "Not written yet"}</Code></TabsContent>
      </Tabs>
    </div>
  )
}
