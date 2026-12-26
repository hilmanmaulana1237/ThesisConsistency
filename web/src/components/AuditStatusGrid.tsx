import { AlertCircle, AlertTriangle, CheckCircle2, HelpCircle } from "lucide-react";
import type { ConsistencyStatus } from "@/lib/thesis-api";

type StatusCounts = Partial<Record<ConsistencyStatus, number>>;

const STATUS_ITEMS: Array<{
  key: ConsistencyStatus;
  label: string;
  icon: typeof CheckCircle2;
  cardClass: string;
  iconClass: string;
  countClass: string;
}> = [
  {
    key: "CONSISTENT",
    label: "Konsisten",
    icon: CheckCircle2,
    cardClass: "border-emerald-200/80 bg-emerald-50/75 text-emerald-900",
    iconClass: "text-emerald-600",
    countClass: "bg-emerald-100/90 text-emerald-800",
  },
  {
    key: "NEEDS_REVIEW",
    label: "Tinjau",
    icon: AlertTriangle,
    cardClass: "border-amber-200/90 bg-amber-50/80 text-amber-950",
    iconClass: "text-amber-600",
    countClass: "bg-amber-100/90 text-amber-900",
  },
  {
    key: "INCONSISTENT",
    label: "Tidak Selaras",
    icon: AlertCircle,
    cardClass: "border-red-200/85 bg-red-50/75 text-red-950",
    iconClass: "text-red-600",
    countClass: "bg-red-100/90 text-red-800",
  },
  {
    key: "INSUFFICIENT_EVIDENCE",
    label: "Kurang Bukti",
    icon: HelpCircle,
    cardClass: "border-slate-200/90 bg-slate-50/90 text-slate-800",
    iconClass: "text-slate-500",
    countClass: "bg-slate-200/75 text-slate-700",
  },
];

export function AuditStatusGrid({ counts }: { counts?: StatusCounts | null | undefined }) {
  return (
    <div className="grid grid-cols-2 gap-2">
      {STATUS_ITEMS.map(({ key, label, icon: Icon, cardClass, iconClass, countClass }) => {
        const value = counts?.[key] ?? 0;
        return (
          <div
            key={key}
            className={`flex min-h-[40px] items-center justify-between gap-2 rounded-2xl border px-3 py-2 ${cardClass}`}
          >
            <span className="flex min-w-0 items-center gap-1.5 text-[11px] font-semibold leading-tight">
              <Icon className={`h-3.5 w-3.5 shrink-0 ${iconClass}`} />
              <span className="truncate">{label}</span>
            </span>
            <span
              className={`inline-flex min-w-[24px] shrink-0 items-center justify-center rounded-lg px-1.5 py-0.5 font-display text-xs font-bold tabular-nums ${countClass}`}
            >
              {value}
            </span>
          </div>
        );
      })}
    </div>
  );
}
