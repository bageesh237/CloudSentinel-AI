import type { HTMLAttributes } from "react";
export type CalendarProps = HTMLAttributes<HTMLDivElement> & { selected?: Date; onSelect?: (date: Date | undefined) => void };
export function Calendar({ className = "", selected, onSelect, ...props }: CalendarProps) {
  const value = selected ? selected.toISOString().slice(0, 10) : "";
  return <div className={`rounded-lg border border-white/10 bg-[#0c1322] p-3 ${className}`} {...props}><input aria-label="Choose date" type="date" value={value} onChange={(event) => onSelect?.(event.target.value ? new Date(`${event.target.value}T00:00:00`) : undefined)} className="rounded border border-white/15 bg-[#080d19] p-2 text-sm text-slate-100" /></div>;
}
