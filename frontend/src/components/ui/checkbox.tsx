import type { InputHTMLAttributes } from "react";
export function Checkbox({ className = "", ...props }: InputHTMLAttributes<HTMLInputElement>) { return <input type="checkbox" className={`size-4 accent-cyan-400 ${className}`} {...props} />; }
