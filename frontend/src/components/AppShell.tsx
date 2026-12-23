import { useState, type ReactNode } from "react";
import { NavLink, Outlet } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import {
  Activity,
  AlertTriangle,
  BellRing,
  Check,
  ChevronRight,
  Cpu,
  Database,
  LayoutDashboard,
  Menu,
  Server,
  Settings,
  ShieldAlert,
  X,
} from "lucide-react";
import { apiGet, apiPost } from "@/lib/api";
import type { Incident, IncidentListResponse, IntegrationStatus } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Toaster } from "@/components/ui/sonner";

const navItems: { label: string; path: string; testId: string; icon: ReactNode }[] = [
  { label: "Overview", path: "/", testId: "nav-overview", icon: <LayoutDashboard /> },
  { label: "Incidents", path: "/incidents", testId: "nav-incidents", icon: <AlertTriangle /> },
  { label: "Security", path: "/security", testId: "nav-security", icon: <ShieldAlert /> },
  { label: "Infrastructure", path: "/infrastructure", testId: "nav-infrastructure", icon: <Server /> },
  { label: "AI Assistant", path: "/ai-assistant", testId: "nav-ai-assistant", icon: <Cpu /> },
  { label: "Settings", path: "/settings", testId: "nav-settings", icon: <Settings /> },
];

const scenarioOptions = [
  { id: "lambda_throttle", label: "Lambda concurrency exhaustion", service: "AWS Lambda", severity: "Critical" },
  { id: "s3_public_exposure", label: "S3 public ACL modification", service: "Amazon S3", severity: "Critical" },
  { id: "apigw_502_spike", label: "API Gateway 502 spike", service: "Amazon API Gateway", severity: "High" },
  { id: "iam_wildcard_admin", label: "IAM wildcard admin escalation", service: "AWS IAM", severity: "High" },
] as const;

function SideNavigation({ onNavigate, integration }: { onNavigate: () => void; integration?: IntegrationStatus }) {
  const { data } = useQuery({
    queryKey: ["incidents", "nav-count"],
    queryFn: () => apiGet<IncidentListResponse>("/incidents"),
    retry: false,
  });
  const activeCount = data?.items.filter((item) => item.status !== "Resolved").length ?? 0;
  return (
    <aside className="flex w-64 shrink-0 flex-col border-r border-white/10 bg-[#080d19] px-4 py-5 max-lg:hidden" data-testid="sidebar-navigation">
      <div className="mb-8 flex items-center gap-3 px-2">
        <div className="relative flex size-9 items-center justify-center rounded-xl border border-cyan-400/30 bg-cyan-400/10 text-cyan-300">
          <Activity className="size-5" />
          <span className="absolute -right-0.5 -top-0.5 size-2 rounded-full bg-emerald-400 shadow-[0_0_8px_rgba(52,211,153,0.8)]" />
        </div>
        <div>
          <div className="font-heading text-sm font-semibold tracking-tight text-slate-100">CloudSentinel</div>
          <div className="font-mono text-[10px] uppercase tracking-[0.18em] text-cyan-400">AI / OPS</div>
        </div>
      </div>
      <div className="mb-3 px-2 text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-500">Operations</div>
      <nav className="space-y-1" aria-label="Primary navigation">
        {navItems.map((item) => (
          <NavLink key={item.path} to={item.path} onClick={onNavigate} data-testid={item.testId} className={({ isActive }) => `group flex items-center gap-3 rounded-lg border px-3 py-2.5 text-sm transition-colors duration-150 ${isActive ? "border-cyan-400/25 bg-cyan-400/10 text-cyan-200" : "border-transparent text-slate-400 hover:border-white/10 hover:bg-white/[0.04] hover:text-slate-100"}`}>
            <span className="[&>svg]:size-4">{item.icon}</span>
            <span className="flex-1">{item.label}</span>
            {item.path === "/incidents" && activeCount > 0 && <span className="font-mono text-[10px] text-rose-300">{activeCount}</span>}
            <ChevronRight className="size-3 opacity-0 transition-opacity group-hover:opacity-60" />
          </NavLink>
        ))}
      </nav>
      <div className="mt-auto rounded-xl border border-cyan-400/15 bg-cyan-400/[0.04] p-4" data-testid="operating-mode-notice">
        <div className="mb-2 flex items-center gap-2 text-xs font-medium text-cyan-200"><Check className="size-3.5" /> {integration?.mode === "live" ? "LIVE mode active" : integration?.mode === "demo" ? "Demo mode active" : "Operating mode unavailable"}</div>
        <p className="text-xs leading-relaxed text-slate-500">{integration?.mode === "live" ? "Live AWS reads use backend credentials. Secrets never reach the browser." : integration?.mode === "demo" ? "Deterministic demo telemetry. Zero AWS credentials stored in the browser." : "The backend mode could not be confirmed."}</p>
        <Badge className="mt-3 border-cyan-400/20 bg-cyan-400/10 font-mono text-[10px] text-cyan-300">{integration?.mode?.toUpperCase() ?? "UNKNOWN"}{integration?.mode === "demo" ? " / SAFE" : ""}</Badge>
      </div>
    </aside>
  );
}

function SimulateDialog({ open, onOpenChange }: { open: boolean; onOpenChange: (open: boolean) => void }) {
  const queryClient = useQueryClient();
  const mutation = useMutation({
    mutationFn: (scenarioId: string) => apiPost<Incident>("/simulate-incident", { scenario_id: scenarioId }),
    onSuccess: (incident) => {
      void queryClient.invalidateQueries({ queryKey: ["incidents"] });
      void queryClient.invalidateQueries({ queryKey: ["dashboard-summary"] });
      toast.success("Demo incident created", { description: `${incident.id} is now visible in Incident Management.` });
      onOpenChange(false);
    },
    onError: () => toast.error("Simulation unavailable", { description: "The demo adapter could not create an incident." }),
  });
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-2xl border-white/10 bg-[#0d1627] text-slate-100" data-testid="modal-simulate-incident">
        <DialogHeader>
          <DialogTitle className="font-heading text-xl text-slate-100">Simulate Cloud Incident</DialogTitle>
          <DialogDescription className="text-slate-400">Trigger a deterministic DEMO event to exercise detection, status workflow, and the incident assistant.</DialogDescription>
        </DialogHeader>
        <div className="grid gap-3 sm:grid-cols-2">
          {scenarioOptions.map((scenario) => (
            <button key={scenario.id} type="button" onClick={() => mutation.mutate(scenario.id)} disabled={mutation.isPending} data-testid={`simulate-scenario-${scenario.id}`} className="group rounded-xl border border-white/10 bg-[#111c30] p-4 text-left transition-colors duration-150 hover:border-cyan-400/35 hover:bg-[#16243d] disabled:opacity-60">
              <div className="mb-3 flex items-center justify-between"><span className="font-mono text-[10px] uppercase tracking-[0.14em] text-cyan-400">DEMO / {scenario.service}</span><ChevronRight className="size-4 text-slate-500 transition-transform group-hover:translate-x-1" /></div>
              <div className="font-medium text-slate-100">{scenario.label}</div>
              <div className={`mt-2 text-xs ${scenario.severity === "Critical" ? "text-rose-300" : "text-amber-300"}`}>{scenario.severity} severity detection path</div>
            </button>
          ))}
        </div>
      </DialogContent>
    </Dialog>
  );
}

function TopBar({ onMenu, onSimulate, integration }: { onMenu: () => void; onSimulate: () => void; integration?: IntegrationStatus }) {
  return (
    <header className="sticky top-0 z-40 flex min-h-16 items-center justify-between gap-4 border-b border-white/10 bg-[#090f1d]/90 px-4 backdrop-blur-xl sm:px-6" data-testid="topbar">
      <div className="flex items-center gap-3"><Button variant="ghost" size="icon-sm" onClick={onMenu} data-testid="btn-mobile-menu" className="lg:hidden"><Menu /></Button><div className="hidden items-center gap-2 text-xs text-slate-500 sm:flex"><span className="size-1.5 rounded-full bg-cyan-400" /> Region <span className="font-mono text-cyan-300">US-EAST-1</span></div></div>
      <div className="flex items-center gap-2 sm:gap-3">
        <div className="hidden items-center gap-2 rounded-full border border-emerald-400/20 bg-emerald-400/[0.06] px-3 py-1.5 text-xs text-emerald-300 md:flex" data-testid="system-health-pill"><span className="size-1.5 animate-pulse rounded-full bg-emerald-400" /> 97.2% operational</div>
        <Badge className="border-purple-400/20 bg-purple-400/10 font-mono text-[10px] text-purple-300" data-testid="adapter-mode-badge"><Database className="mr-1 size-3" /> {integration?.adapter ?? "Mode unavailable"}</Badge>
        {integration?.mode === "demo" && <Button variant="outline" size="sm" onClick={onSimulate} data-testid="btn-simulate-incident" className="border-cyan-400/25 bg-cyan-400/[0.06] text-cyan-200 hover:bg-cyan-400/10"><BellRing /> <span className="hidden sm:inline">Simulate incident</span></Button>}
      </div>
    </header>
  );
}

function PersistenceNotice() {
  const { data } = useQuery({
    queryKey: ["integration-status"],
    queryFn: () => apiGet<IntegrationStatus>("/integration/status"),
    retry: false,
  });
  if (data?.persistence_mode !== "memory-demo") return null;
  return (
    <div className="flex items-start gap-2 border-b border-amber-400/20 bg-amber-400/[0.06] px-4 py-3 text-xs text-amber-200 sm:px-6" role="status" data-testid="memory-storage-notice">
      <AlertTriangle className="mt-0.5 size-4 shrink-0" />
      <span>MongoDB unavailable — DEMO data and edits are in memory only and will be lost when the backend stops.</span>
    </div>
  );
}

export default function AppShell() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [simulateOpen, setSimulateOpen] = useState(false);
  const { data: integration } = useQuery({ queryKey: ["integration-status"], queryFn: () => apiGet<IntegrationStatus>("/integration/status"), retry: false });
  return (
    <div className="min-h-svh bg-[#070b14] text-slate-100">
      <div className={`fixed inset-0 z-50 bg-[#080d19] p-4 lg:hidden ${mobileOpen ? "block" : "hidden"}`}>
        <div className="mb-5 flex items-center justify-between"><span className="font-heading font-semibold">CloudSentinel AI</span><Button variant="ghost" size="icon-sm" onClick={() => setMobileOpen(false)} data-testid="btn-close-mobile-menu"><X /></Button></div>
        <div className="space-y-1">{navItems.map((item) => <NavLink key={item.path} to={item.path} onClick={() => setMobileOpen(false)} data-testid={`${item.testId}-mobile`} className={({ isActive }) => `flex items-center gap-3 rounded-lg px-3 py-3 text-sm ${isActive ? "bg-cyan-400/10 text-cyan-200" : "text-slate-400"}`}><span className="[&>svg]:size-4">{item.icon}</span>{item.label}</NavLink>)}</div>
      </div>
      <div className="flex min-h-svh"><SideNavigation onNavigate={() => setMobileOpen(false)} integration={integration} /><div className="min-w-0 flex-1"><TopBar onMenu={() => setMobileOpen(true)} onSimulate={() => setSimulateOpen(true)} integration={integration} /><PersistenceNotice /><main className="mx-auto max-w-[1680px] p-4 sm:p-6 lg:p-8"><Outlet /></main></div></div>
      {integration?.mode === "demo" && <SimulateDialog open={simulateOpen} onOpenChange={setSimulateOpen} />}
      <Toaster richColors />
    </div>
  );
}