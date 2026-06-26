interface Props {
  label: string;
  value: number;
  min: number;
  max: number;
  step?: number;
  onChange: (v: number) => void;
  fmt?: (v: number) => string;
}

export default function Slider({ label, value, min, max, step = 1, onChange, fmt }: Props) {
  return (
    <label className="block">
      <div className="flex justify-between text-[11px] text-[var(--color-muted)] mb-0.5">
        <span>{label}</span>
        <span className="tabular-nums text-[var(--color-ink)]">{fmt ? fmt(value) : value}</span>
      </div>
      <input
        type="range"
        min={min} max={max} step={step} value={value}
        onChange={(e) => onChange(parseFloat(e.target.value))}
      />
    </label>
  );
}
