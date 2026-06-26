import { create } from "zustand";
import { api } from "./api";
import {
  type Attempt, type CleanParams, type EvalResult, type Fiducial, type FidName,
  type ImagesetSummary, type ProcessingParams, type ScanResult, type TemplateSet,
  type TestResult, defaultClean, defaultProc, groupOf,
} from "./types";

type Mode = "survey" | "define";

interface JobState {
  id: string | null;
  status: string;
  done: number;
  total: number;
  result: EvalResult | null;
  error: string | null;
}

interface Store {
  imagesets: ImagesetSummary[];
  scan: ScanResult | null;
  ts: TemplateSet | null;
  selected: FidName | null;
  mode: Mode;
  refMeta: { width: number; height: number } | null; // true dims of the reference frame

  test: TestResult | null;
  testing: boolean;
  job: JobState;
  attempts: Attempt[];
  showCompare: boolean;

  loadImagesets: () => Promise<void>;
  openImageset: (dir: string) => Promise<void>;
  setRefMeta: (w: number, h: number) => void;
  setMode: (m: Mode) => void;
  select: (n: FidName | null) => void;

  fiducial: (n: FidName) => Fiducial | undefined;
  upsertFiducial: (n: FidName, patch: Partial<Fiducial>) => void;
  setProc: (n: FidName, patch: Partial<ProcessingParams>) => void;
  removeFiducial: (n: FidName) => void;

  setClean: (patch: Partial<CleanParams>) => void;
  setTsField: <K extends keyof TemplateSet>(k: K, v: TemplateSet[K]) => void;

  runTest: () => Promise<void>;
  runEvaluate: (label: string, downsample?: number) => Promise<void>;
  pollJob: () => Promise<void>;

  loadAttempts: () => Promise<void>;
  loadAttempt: (a: Attempt) => void;
  setShowCompare: (b: boolean) => void;
}

function blankTemplateSet(scan: ScanResult): TemplateSet {
  return {
    imageset_id: scan.id,
    imageset_dir: scan.dir,
    reference_id: scan.reference_id,
    fiducials: [],
    clean: defaultClean(),
    midside_template: "box",
    position_reject_px: 150,
    search_margin_px: null,
  };
}

export const useStore = create<Store>((set, get) => ({
  imagesets: [],
  scan: null,
  ts: null,
  selected: null,
  mode: "survey",
  refMeta: null,
  test: null,
  testing: false,
  job: { id: null, status: "idle", done: 0, total: 0, result: null, error: null },
  attempts: [],
  showCompare: false,

  loadImagesets: async () => set({ imagesets: (await api.imagesets()).imagesets }),

  openImageset: async (dir) => {
    const scan = await api.scan(dir);
    set({ scan, ts: blankTemplateSet(scan), selected: null, mode: "survey", test: null, refMeta: null });
    get().loadAttempts();
  },

  setRefMeta: (width, height) => set({ refMeta: { width, height } }),
  setMode: (mode) => set({ mode }),
  select: (selected) => set({ selected, mode: selected ? "define" : get().mode }),

  fiducial: (n) => get().ts?.fiducials.find((f) => f.name === n),

  upsertFiducial: (n, patch) => {
    const ts = get().ts;
    if (!ts) return;
    const existing = ts.fiducials.find((f) => f.name === n);
    let fiducials: Fiducial[];
    if (existing) {
      fiducials = ts.fiducials.map((f) => (f.name === n ? { ...f, ...patch } : f));
    } else {
      const f: Fiducial = {
        name: n, group: groupOf(n),
        center: patch.center ?? [0, 0],
        box: patch.box ?? [0, 0, 0, 0],
        proc: patch.proc ?? defaultProc(),
        ...patch,
      };
      fiducials = [...ts.fiducials, f];
    }
    set({ ts: { ...ts, fiducials } });
  },

  setProc: (n, patch) => {
    const f = get().fiducial(n);
    if (!f) return;
    get().upsertFiducial(n, { proc: { ...f.proc, ...patch } });
  },

  removeFiducial: (n) => {
    const ts = get().ts;
    if (!ts) return;
    set({ ts: { ...ts, fiducials: ts.fiducials.filter((f) => f.name !== n) },
          selected: get().selected === n ? null : get().selected });
  },

  setClean: (patch) => {
    const ts = get().ts;
    if (!ts) return;
    set({ ts: { ...ts, clean: { ...ts.clean, ...patch } } });
  },

  setTsField: (k, v) => {
    const ts = get().ts;
    if (!ts) return;
    set({ ts: { ...ts, [k]: v } });
  },

  runTest: async () => {
    const { ts, scan } = get();
    if (!ts || !scan || ts.fiducials.length === 0) return;
    set({ testing: true });
    try {
      const ids = scan.sample_ids.length ? scan.sample_ids
        : scan.frames.filter((f) => f.id !== ts.reference_id).slice(0, 2).map((f) => f.id);
      const test = await api.test(ts, ids);
      set({ test });
    } finally {
      set({ testing: false });
    }
  },

  runEvaluate: async (label, downsample) => {
    const { ts } = get();
    if (!ts) return;
    const { job_id } = await api.evaluate(ts, { label, downsample });
    set({ job: { id: job_id, status: "running", done: 0, total: 0, result: null, error: null } });
    get().pollJob();
  },

  pollJob: async () => {
    const id = get().job.id;
    if (!id) return;
    const j = await api.job(id);
    set({ job: { id, status: j.status, done: j.done, total: j.total, result: j.result, error: j.error } });
    if (j.status === "running") {
      setTimeout(() => get().pollJob(), 600);
    } else if (j.status === "done") {
      get().loadAttempts();
    }
  },

  loadAttempts: async () => {
    const id = get().scan?.id;
    if (!id) return;
    set({ attempts: (await api.attempts(id)).attempts });
  },

  loadAttempt: (a) => set({ ts: a.template_set, selected: null, mode: "survey",
                            job: { id: null, status: "idle", done: 0, total: 0, result: a.result, error: null } }),

  setShowCompare: (showCompare) => set({ showCompare }),
}));
