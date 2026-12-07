import React from "react";

const STYLES = {
  pending: "bg-amber-500/15 text-amber-300 border-amber-500/30",
  accepted: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  rejected: "bg-rose-500/15 text-rose-300 border-rose-500/30",
  cancelled: "bg-slate-700/60 text-slate-400 border-slate-600",
  "To Do": "bg-slate-700/60 text-slate-300 border-slate-600",
  "In Progress": "bg-blue-500/15 text-blue-300 border-blue-500/30",
  Completed: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  Recruiting: "bg-violet-500/15 text-violet-300 border-violet-500/30",
  Active: "bg-blue-500/15 text-blue-300 border-blue-500/30",
};

export default function StatusBadge({ label }) {
  const cls = STYLES[label] || "bg-slate-800 text-slate-300 border-slate-700";
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${cls}`}>
      {label}
    </span>
  );
}
