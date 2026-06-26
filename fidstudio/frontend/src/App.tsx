import { useState } from "react";
import { useStore } from "./store";
import HistoryRail from "./panels/HistoryRail";
import SurveyCanvas from "./panels/SurveyCanvas";
import DefineCanvas from "./panels/DefineCanvas";
import TemplateInspector from "./panels/TemplateInspector";
import ProcessingControls from "./panels/ProcessingControls";
import TestStrip from "./panels/TestStrip";
import QAResults from "./panels/QAResults";
import CompareView from "./panels/CompareView";

function ModeToggle() {
  const mode = useStore((s) => s.mode);
  const setMode = useStore((s) => s.setMode);
  const selected = useStore((s) => s.selected);
  return (
    <div className="flex rounded overflow-hidden border border-[var(--color-edge)]">
      {(["survey", "define"] as const).map((m) => (
        <button
          key={m}
          onClick={() => setMode(m)}
          disabled={m === "define" && !selected}
          className="px-3 py-1 text-[12px] capitalize disabled:opacity-40"
          style={{ background: mode === m ? "var(--color-accent)" : "transparent", color: mode === m ? "#fff" : "var(--color-muted)" }}
        >
          {m}
        </button>
      ))}
    </div>
  );
}

function Toolbar() {
  const scan = useStore((s) => s.scan);
  const ts = useStore((s) => s.ts);
  const runTest = useStore((s) => s.runTest);
  const testing = useStore((s) => s.testing);
  const runEvaluate = useStore((s) => s.runEvaluate);
  const job = useStore((s) => s.job);
  const hasFids = (ts?.fiducials.length ?? 0) > 0;

  const evaluate = () => {
    const label = prompt("Label this attempt:", `attempt ${new Date().toLocaleTimeString()}`);
    if (label) runEvaluate(label);
  };

  if (!scan) return <div className="h-[41px] border-b border-[var(--color-edge)]" />;
  return (
    <div className="flex items-center gap-3 px-3 py-2 border-b border-[var(--color-edge)]">
      <ModeToggle />
      <div className="flex-1" />
      <button onClick={runTest} disabled={!hasFids || testing}
              className="px-3 py-1 text-[12px] rounded border border-[var(--color-edge)] hover:border-[var(--color-accent)] disabled:opacity-40">
        {testing ? "testing…" : "Test on samples"}
      </button>
      <button onClick={evaluate} disabled={!hasFids || job.status === "running"}
              className="px-3 py-1 text-[12px] rounded bg-[var(--color-accent)] text-white disabled:opacity-40">
        {job.status === "running" ? `evaluating ${job.done}/${job.total}` : "Full evaluate"}
      </button>
    </div>
  );
}

function BottomDrawer() {
  const [tab, setTab] = useState<"test" | "qa">("test");
  const [open, setOpen] = useState(true);
  const test = useStore((s) => s.test);
  const job = useStore((s) => s.job);
  const showQaDot = job.status === "running" || !!job.result;

  return (
    <div className="border-t border-[var(--color-edge)] panel flex flex-col" style={{ height: open ? 240 : 34 }}>
      <div className="flex items-center gap-2 px-3 h-[34px] shrink-0">
        {(["test", "qa"] as const).map((t) => (
          <button key={t} onClick={() => { setTab(t); setOpen(true); }}
                  className="text-[12px] px-2 py-0.5 rounded uppercase tracking-wide"
                  style={{ color: tab === t ? "var(--color-ink)" : "var(--color-muted)", background: tab === t ? "var(--color-panel2)" : "transparent" }}>
            {t === "test" ? "Test" : "QA"}
            {t === "test" && test && <span className="ml-1 text-[var(--color-good)]">•</span>}
            {t === "qa" && showQaDot && <span className="ml-1 text-[var(--color-accent)]">•</span>}
          </button>
        ))}
        <div className="flex-1" />
        <button onClick={() => setOpen((o) => !o)} className="text-[var(--color-muted)] text-[12px]">{open ? "▾" : "▸"}</button>
      </div>
      {open && <div className="flex-1 overflow-hidden">{tab === "test" ? <TestStrip /> : <QAResults />}</div>}
    </div>
  );
}

export default function App() {
  const scan = useStore((s) => s.scan);
  const mode = useStore((s) => s.mode);
  const showCompare = useStore((s) => s.showCompare);

  return (
    <div className="h-full flex">
      <div className="w-64 shrink-0"><HistoryRail /></div>

      <div className="flex-1 flex flex-col min-w-0">
        <Toolbar />
        <div className="flex-1 flex min-h-0">
          <div className="flex-1 min-w-0 flex flex-col">
            {!scan
              ? <div className="flex-1 grid place-items-center text-[var(--color-muted)]">Select an image set to begin.</div>
              : <div className="flex-1 min-h-0">{mode === "survey" ? <SurveyCanvas /> : <DefineCanvas />}</div>}
            {scan && <BottomDrawer />}
          </div>

          {scan && (
            <div className="w-80 shrink-0 panel border-l overflow-y-auto">
              <TemplateInspector />
              <ProcessingControls />
            </div>
          )}
        </div>
      </div>

      {showCompare && <CompareView />}
    </div>
  );
}
