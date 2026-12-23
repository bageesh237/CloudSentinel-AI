import type { TextareaHTMLAttributes } from "react";
export function Textarea({ className = "", ...props }: TextareaHTMLAttributes<HTMLTextAreaElement>) { return <textarea className={`min-h-24 w-full rounded-lg border border-white/15 bg-[#080d19] px-3 py-2 text-sm text-slate-100 outline-none focus:border-cyan-400 ${className}`} {...props} />; }
