// Shared types mirroring fidstudio/backend/schemas.py

export type FidName =
  | "tl" | "tr" | "br" | "bl"
  | "left" | "top" | "right" | "bottom";

export const CORNERS: FidName[] = ["tl", "tr", "br", "bl"];
export const MIDSIDES: FidName[] = ["left", "top", "right", "bottom"];

export interface Frame { id: string; name: string; path: string }

export interface ImagesetSummary { id: string; name: string; dir: string; n_frames: number }

export interface ScanResult {
  id: string;
  name: string;
  dir: string;
  dims: [number, number] | null;
  frames: Frame[];
  reference_id: string;
  sample_ids: string[];
}

export interface CleanParams {
  clahe_clip: number;
  clahe_tile: [number, number];
  stretch: [number, number];
}

export interface ProcessingParams {
  threshold: { mode: "manual" | "otsu"; level?: number } | null;
  morph: { op: "close" | "open" | "dilate" | "erode"; ksize: number; iter: number; fill_holes: boolean } | null;
  invert: boolean;
  masks: { x0: number; y0: number; x1: number; y1: number }[];
}

export interface Fiducial {
  name: FidName;
  group: "corner" | "midside";
  center: [number, number];     // full-res
  box: [number, number, number, number]; // x0,y0,x1,y1 full-res
  proc: ProcessingParams;
}

export interface TemplateSet {
  imageset_id: string;
  imageset_dir: string;
  reference_id: string;
  fiducials: Fiducial[];
  clean: CleanParams;
  midside_template: "strip" | "box";
  position_reject_px: number;
  search_margin_px: number | null;
}

export interface FidResult { score: number; position: [number, number]; ok: boolean }

export interface TestResult {
  frames: { frame_id: string; name: string; fids: Record<string, FidResult> }[];
}

export interface ScatterCfg {
  n: number;
  pp_mean: [number, number];
  pp_x_std: number; pp_y_std: number;
  pp_x_range: number; pp_y_range: number;
  pp_radial_rms: number; pp_radial_max: number;
  pps: [number, number][];
  n_fiducials_position_rejected: number;
}

export interface EvalSummary {
  image_size: [number, number];
  image_centre: [number, number];
  position_reject_px: number;
  search_margin_px: number | null;
  n_frames: number;
  configs: Record<string, ScatterCfg>;
}

export interface EvalResult {
  summary: EvalSummary;
  per_frame: { frame: string; scores: Record<string, number>; positions: Record<string, [number, number]> }[];
  overlays?: string[];
}

export interface Attempt {
  id: string;
  label: string;
  created: string;
  template_set: TemplateSet;
  result: EvalResult | null;
  winner: boolean;
  headline: number | null; // corner4 (or best) radial_rms
}

export function defaultProc(): ProcessingParams {
  return { threshold: null, morph: null, invert: false, masks: [] };
}

export function defaultClean(): CleanParams {
  return { clahe_clip: 2.0, clahe_tile: [8, 8], stretch: [0.1, 99.9] };
}

export function groupOf(name: FidName): "corner" | "midside" {
  return (CORNERS as string[]).includes(name) ? "corner" : "midside";
}
