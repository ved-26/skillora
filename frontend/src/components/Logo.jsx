import React from "react";

export default function Logo({ size = "md" }) {
  const iconDim = size === "sm" ? "w-7 h-7" : "w-9 h-9";
  const textCls = size === "sm" ? "text-lg" : "text-xl";

  return (
    <div className="inline-flex items-center gap-2.5 select-none">
      <div
        className={`${iconDim} rounded-xl bg-gradient-to-br from-blue-500 to-violet-600 flex items-center justify-center shadow-lg shadow-blue-500/20`}
      >
        <svg viewBox="0 0 24 24" className="w-5 h-5 text-white" fill="none" stroke="currentColor" strokeWidth="2">
          <circle cx="6" cy="12" r="2.5" />
          <circle cx="18" cy="6" r="2.5" />
          <circle cx="18" cy="18" r="2.5" />
          <path d="M8.3 11L15.7 7.1M8.3 13l7.4 3.9" strokeLinecap="round" />
        </svg>
      </div>
      <span className={`${textCls} font-bold tracking-tight text-white`}>
        SKILL<span className="text-blue-400">ORA</span>
      </span>
    </div>
  );
}
