import type { ReactNode, HTMLAttributes } from "react";
export function Sheet({children}:{children:ReactNode}) { return <>{children}</>; }
export function SheetTrigger({children,onClick,...props}:{children:ReactNode;onClick?:()=>void;[key:string]:unknown}) { return <button type="button" onClick={onClick} {...props}>{children}</button>; }
export function SheetContent({children,className="",side="right",...props}:HTMLAttributes<HTMLDivElement>&{side?:"top"|"right"|"bottom"|"left"}) { const position=side==="left"?"left-0 top-0 h-full w-[min(90vw,24rem)]":side==="top"?"left-0 top-0 w-full":side==="bottom"?"bottom-0 left-0 w-full":"right-0 top-0 h-full w-[min(90vw,24rem)]"; return <div role="dialog" aria-modal="true" className={`fixed z-50 border border-white/10 bg-[#0c1322] p-5 shadow-2xl ${position} ${className}`} {...props}>{children}</div>; }
export function SheetHeader({children}:{children:ReactNode}) { return <div className="mb-4">{children}</div>; }
export function SheetTitle({children}:{children:ReactNode}) { return <h2 className="text-lg font-semibold">{children}</h2>; }
export function SheetDescription({children}:{children:ReactNode}) { return <p className="mt-1 text-sm text-slate-400">{children}</p>; }
export function SheetClose({children,onClick}:{children:ReactNode;onClick?:()=>void}) { return <button type="button" onClick={onClick}>{children}</button>; }
