import type { ReactNode, HTMLAttributes } from "react";
export function Dialog({children,open=true}:{children:ReactNode;open?:boolean;onOpenChange?:(v:boolean)=>void}){if(!open)return null;return <div data-dialog-root="true">{children}</div>}
export function DialogContent({children,className="",...props}:HTMLAttributes<HTMLDivElement>){return <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/65 p-4"><div role="dialog" aria-modal="true" className={`max-h-[90vh] w-full overflow-auto rounded-xl border border-white/15 bg-[#0c1322] p-5 shadow-2xl ${className}`} {...props}>{children}</div></div>}
export function DialogDescription({children,...props}:HTMLAttributes<HTMLParagraphElement>){return <p className="mt-2 text-sm text-slate-400" {...props}>{children}</p>}
export function DialogHeader({children,...props}:HTMLAttributes<HTMLDivElement>){return <div className="mb-4" {...props}>{children}</div>}
export function DialogTitle({children,...props}:HTMLAttributes<HTMLHeadingElement>){return <h2 className="text-lg font-semibold text-slate-100" {...props}>{children}</h2>}
