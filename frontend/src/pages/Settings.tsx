import { useQuery } from "@tanstack/react-query";
import { CheckCircle2, Cloud, LockKeyhole, Radio, ServerCog, ShieldCheck } from "lucide-react";
import { apiGet } from "@/lib/api";
import type { IntegrationStatus } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";

export default function Settings() {
  const { data } = useQuery({ queryKey: ["integration-status"], queryFn: () => apiGet<IntegrationStatus>("/integration/status"), retry: false });
  const architectureStatus = data?.mode === "live"
    ? "LIVE mode is active. AWS reads use backend credentials; no infrastructure is deployed automatically."
    : data?.mode === "demo"
      ? "DEMO mode is active. Visible telemetry is deterministic demo data. Terraform is reviewable only; no infrastructure is deployed automatically."
      : "Operating mode is unavailable until the backend reports its configuration.";

  return <div className="space-y-6" data-testid="settings-page">
    <section className="border-b border-white/10 pb-6">
      <div className="mb-2 flex items-center gap-2 text-[10px] font-semibold uppercase tracking-[0.2em] text-slate-400"><ServerCog className="size-3.5" /> Control plane configuration</div>
      <h1 className="font-heading text-2xl font-semibold tracking-tight text-slate-100 sm:text-3xl">Settings & AWS architecture</h1>
      <p className="mt-2 max-w-3xl text-sm text-slate-400">Operational configuration is read from the backend environment. Secrets never render in this dashboard.</p>
    </section>
    <div className="grid gap-4 xl:grid-cols-2">
      <Card className="border-white/10 bg-[#0c1322] p-5" data-testid="aws-integration-status">
        <div className="flex items-start justify-between">
          <div>
            <div className="mb-2 flex items-center gap-2 text-sm font-medium text-slate-200"><Cloud className="size-4 text-cyan-300" /> AWS integration configuration</div>
            <p className="text-sm leading-relaxed text-slate-400">{data?.message ?? "Loading integration status…"}</p>
          </div>
          <Badge className="border-emerald-400/20 bg-emerald-400/10 font-mono text-[10px] text-emerald-300">{data?.mode?.toUpperCase() ?? "UNKNOWN"}</Badge>
        </div>
        <div className="mt-5 grid gap-3 sm:grid-cols-3">
          <div className="rounded-lg border border-white/[0.06] bg-[#080d19] p-4"><div className="text-[10px] uppercase tracking-wider text-slate-600">Adapter</div><div className="mt-2 font-mono text-sm text-cyan-300">{data?.adapter ?? "Mode unavailable"}</div></div>
          <div className="rounded-lg border border-white/[0.06] bg-[#080d19] p-4"><div className="text-[10px] uppercase tracking-wider text-slate-600">AWS region</div><div className="mt-2 font-mono text-sm text-slate-200">{data?.region ?? "us-east-1"}</div></div>
          <div className="rounded-lg border border-white/[0.06] bg-[#080d19] p-4"><div className="text-[10px] uppercase tracking-wider text-slate-600">Persistence</div><div className="mt-2 font-mono text-sm text-slate-200">{data?.persistence_mode === "memory-demo" ? "In-memory demo only" : data?.persistence_mode === "mongodb" ? "MongoDB" : "Checking…"}</div></div>
        </div>
        <div className="mt-4 flex items-center gap-2 text-xs text-emerald-300"><CheckCircle2 className="size-4" /> Credentials exposed to browser: no</div>
      </Card>
      <Card className="border-white/10 bg-[#0c1322] p-5">
        <div className="mb-2 flex items-center gap-2 text-sm font-medium text-slate-200"><Radio className="size-4 text-purple-300" /> Alerting & notifications</div>
        <div className="space-y-3 text-sm">
          <div className="flex items-center justify-between border-b border-white/[0.06] py-3"><span className="text-slate-500">Amazon SNS notifications</span><Badge variant="outline" className="border-white/10 text-slate-400">Ready for live config</Badge></div>
          <div className="flex items-center justify-between border-b border-white/[0.06] py-3"><span className="text-slate-500">Notification threshold</span><span className="font-mono text-xs text-slate-300">Critical + High</span></div>
          <div className="flex items-center justify-between py-3"><span className="text-slate-500">Demo simulations</span><span className="font-mono text-xs text-cyan-300">{data?.mode === "demo" ? "Enabled" : data?.mode === "live" ? "Disabled" : "Unavailable"}</span></div>
        </div>
      </Card>
    </div>
    <Card className="border-white/10 bg-[#0c1322] p-5" data-testid="architecture-reference">
      <div className="mb-5 flex items-center gap-2 text-sm font-medium text-slate-200"><ShieldCheck className="size-4 text-cyan-300" /> Event-driven reference architecture</div>
      <div className="grid gap-2 text-center text-xs md:grid-cols-5">
        <div className="rounded-lg border border-white/10 bg-[#111c30] p-4"><div className="font-medium text-slate-200">CloudTrail</div><div className="mt-1 text-slate-500">API activity</div></div>
        <div className="hidden items-center justify-center text-cyan-400 md:flex">→</div>
        <div className="rounded-lg border border-white/10 bg-[#111c30] p-4"><div className="font-medium text-slate-200">EventBridge</div><div className="mt-1 text-slate-500">Rules & routing</div></div>
        <div className="hidden items-center justify-center text-cyan-400 md:flex">→</div>
        <div className="rounded-lg border border-white/10 bg-[#111c30] p-4"><div className="font-medium text-slate-200">Lambda processor</div><div className="mt-1 text-slate-500">Classify / persist</div></div>
        <div className="rounded-lg border border-white/10 bg-[#111c30] p-4"><div className="font-medium text-slate-200">S3 + SNS</div><div className="mt-1 text-slate-500">Archive / alert</div></div>
        <div className="rounded-lg border border-cyan-400/20 bg-cyan-400/[0.06] p-4"><div className="font-medium text-cyan-200">FastAPI API</div><div className="mt-1 text-slate-500">Dashboard boundary</div></div>
      </div>
      <div className="mt-6 rounded-lg border border-amber-400/20 bg-amber-400/[0.05] p-4 text-xs leading-relaxed text-amber-200"><LockKeyhole className="mr-2 inline size-4" /> {architectureStatus}</div>
    </Card>
  </div>;
}
