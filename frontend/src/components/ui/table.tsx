import type { TableHTMLAttributes, HTMLAttributes, TdHTMLAttributes, ThHTMLAttributes } from "react";
export function Table({className="",...props}:TableHTMLAttributes<HTMLTableElement>){return <div className="w-full overflow-x-auto"><table className={`w-full caption-bottom text-sm ${className}`} {...props}/></div>}
export function TableHeader(props:HTMLAttributes<HTMLTableSectionElement>){return <thead className="border-b border-white/10 [&_tr]:border-b" {...props}/>}
export function TableBody(props:HTMLAttributes<HTMLTableSectionElement>){return <tbody className="[&_tr:last-child]:border-0" {...props}/>}
export function TableFooter(props:HTMLAttributes<HTMLTableSectionElement>){return <tfoot className="border-t border-white/10 font-medium" {...props}/>}
export function TableRow({className="",...props}:HTMLAttributes<HTMLTableRowElement>){return <tr className={`border-b border-white/5 hover:bg-white/[0.03] ${className}`} {...props}/>}
export function TableHead({className="",...props}:ThHTMLAttributes<HTMLTableCellElement>){return <th className={`h-10 px-3 text-left align-middle text-xs font-semibold text-slate-400 ${className}`} {...props}/>}
export function TableCell({className="",...props}:TdHTMLAttributes<HTMLTableCellElement>){return <td className={`p-3 align-middle text-slate-300 ${className}`} {...props}/>}
export function TableCaption(props:HTMLAttributes<HTMLTableCaptionElement>){return <caption className="mt-3 text-xs text-slate-500" {...props}/>}
