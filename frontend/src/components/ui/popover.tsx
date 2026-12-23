import { createContext, useContext, useState, type ReactNode, type HTMLAttributes, type ButtonHTMLAttributes } from "react";
const Context = createContext<{open:boolean;setOpen:(v:boolean)=>void}|null>(null);
export function Popover({ children, open: controlled, onOpenChange }: {children:ReactNode;open?:boolean;onOpenChange?:(v:boolean)=>void}) { const [local,setLocal]=useState(false); const open=controlled??local; const setOpen=(v:boolean)=>{setLocal(v);onOpenChange?.(v)}; return <Context.Provider value={{open,setOpen}}><div className="relative inline-block">{children}</div></Context.Provider>; }
export function PopoverTrigger({ children, ...props }: ButtonHTMLAttributes<HTMLButtonElement>) { const c=useContext(Context); return <button type="button" aria-expanded={c?.open??false} onClick={()=>c?.setOpen(!c.open)} {...props}>{children}</button>; }
export function PopoverContent({ children, className="", ...props }: HTMLAttributes<HTMLDivElement>) { const c=useContext(Context); if(!c?.open)return null; return <div role="dialog" className={`absolute left-0 top-full z-50 mt-2 min-w-48 rounded-lg border border-white/10 bg-[#0d1627] p-3 shadow-xl ${className}`} {...props}>{children}</div>; }
export function PopoverDescription({children}:{children:ReactNode}) { return <p className="text-xs text-slate-400">{children}</p>; }
export function PopoverHeader({children}:{children:ReactNode}) { return <div className="mb-2">{children}</div>; }
export function PopoverTitle({children}:{children:ReactNode}) { return <h3 className="text-sm font-semibold">{children}</h3>; }
