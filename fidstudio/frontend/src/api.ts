import type {
  Attempt, CleanParams, EvalResult, ImagesetSummary, ProcessingParams,
  ScanResult, TemplateSet, TestResult,
} from "./types";

async function jget<T>(url: string): Promise<T> {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
  return r.json();
}
async function jpost<T>(url: string, body: unknown): Promise<T> {
  const r = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
  return r.json();
}

// clean params -> query string fragment shared by preview/crop image URLs
export function cleanQS(c: CleanParams): string {
  return `clahe_clip=${c.clahe_clip}&clahe_tile=${c.clahe_tile[0]},${c.clahe_tile[1]}` +
    `&stretch_lo=${c.stretch[0]}&stretch_hi=${c.stretch[1]}`;
}

export const previewUrl = (fid: string, c: CleanParams, width = 2000, clean = true) =>
  `/api/frame/${fid}/preview?width=${width}&clean=${clean}&${cleanQS(c)}`;

export const cropUrl = (fid: string, c: CleanParams, cx: number, cy: number, half: number, clean = true) =>
  `/api/frame/${fid}/crop?cx=${Math.round(cx)}&cy=${Math.round(cy)}&half=${half}&clean=${clean}&${cleanQS(c)}`;

export interface ImageWithMeta { url: string; meta: any }

// fetch an image endpoint as a blob URL + parse its X-Meta header (per-frame dims etc.)
export async function fetchImage(url: string): Promise<ImageWithMeta> {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
  const meta = JSON.parse(r.headers.get("X-Meta") ?? "{}");
  const blob = await r.blob();
  return { url: URL.createObjectURL(blob), meta };
}

export const api = {
  imagesets: () => jget<{ imagesets: ImagesetSummary[] }>("/api/imagesets"),
  scan: (dir: string) => jpost<ScanResult>("/api/imagesets/scan", { dir }),

  templatePreview: (reference_id: string, box: number[], clean: CleanParams, proc: ProcessingParams) =>
    fetch("/api/template/preview", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ reference_id, box, clean, proc }),
    }).then(async (r) => {
      if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
      const meta = JSON.parse(r.headers.get("X-Meta") ?? "{}");
      return { url: URL.createObjectURL(await r.blob()), meta };
    }),

  test: (template_set: TemplateSet, frame_ids: string[]) =>
    jpost<TestResult>("/api/template/test", { template_set, frame_ids }),

  evaluate: (template_set: TemplateSet, opts: { frame_ids?: string[]; downsample?: number; label?: string }) =>
    jpost<{ job_id: string }>("/api/evaluate", { template_set, ...opts }),

  job: (id: string) => jget<{ status: string; done: number; total: number; result: EvalResult | null; error: string | null }>(`/api/jobs/${id}`),

  attempts: (imageset_id: string) => jget<{ attempts: Attempt[] }>(`/api/attempts?imageset_id=${imageset_id}`),
  setWinner: (id: string) => jpost<Attempt>(`/api/attempts/${id}/winner`, {}),
  export: (id: string, out_dir: string) => jpost<{ written: string[]; config: string }>(`/api/attempts/${id}/export`, { out_dir, winner: true }),
};

// SSE for live evaluate progress
export function jobEvents(id: string, onMsg: (m: any) => void): () => void {
  const es = new EventSource(`/api/jobs/${id}/events`);
  es.onmessage = (e) => { try { onMsg(JSON.parse(e.data)); } catch { /* ignore */ } };
  es.onerror = () => es.close();
  return () => es.close();
}
