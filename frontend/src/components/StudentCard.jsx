import React from "react";
import { Clock, ExternalLink, Github, UserPlus } from "lucide-react";

function isSafeGithub(url) {
  return typeof url === "string" && /^https?:\/\/(www\.)?github\.com\/[A-Za-z0-9_.-]+\/?$/.test(url);
}

export default function StudentCard({ student, onInvite, actionLabel = "Invite to Project", isSelf = false }) {
  const initials = (student.name || "S")
    .split(" ")
    .map((n) => n[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();

  return (
    <div className="card-surface p-5 flex flex-col justify-between hover:border-blue-500/40 transition">
      <div>
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-3">
            <div
              className="w-11 h-11 rounded-full flex items-center justify-center text-white font-semibold text-sm shrink-0"
              style={{ backgroundColor: student.avatar_color || "#3B82F6" }}
            >
              {initials}
            </div>
            <div>
              <div className="flex items-center gap-2 flex-wrap">
                <h3 className="font-semibold text-white text-base">{student.name}</h3>
                {student.is_demo && (
                  <span className="text-[10px] uppercase tracking-wider px-1.5 py-0.5 rounded bg-violet-500/15 text-violet-300 border border-violet-500/30">
                    Demo Profile
                  </span>
                )}
              </div>
              <p className="text-xs text-slate-400">
                {student.department} • {student.year}
              </p>
              <p className="text-[11px] text-slate-500">{student.college}</p>
            </div>
          </div>
        </div>

        <p className="mt-3 text-sm text-slate-300 line-clamp-2">{student.bio || "No introduction added yet."}</p>

        {student.preferred_roles?.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-1.5">
            {student.preferred_roles.map((r) => (
              <span key={r} className="text-[11px] px-2 py-0.5 rounded bg-blue-500/10 text-blue-300 border border-blue-500/20">
                {r}
              </span>
            ))}
          </div>
        )}

        <div className="mt-3">
          <div className="flex items-center justify-between mb-1.5">
            <span className="text-xs font-medium text-slate-400">Self-Declared Skills</span>
          </div>
          <div className="flex flex-wrap gap-1.5">
            {(student.skills || []).slice(0, 6).map((sk) => (
              <span
                key={sk.name}
                className="text-xs px-2 py-0.5 rounded-md bg-slate-800 text-slate-200 border border-slate-700"
                title={`Self-declared proficiency: ${sk.proficiency}/5`}
              >
                {sk.name} <span className="text-slate-400 text-[10px]">({sk.proficiency}/5)</span>
              </span>
            ))}
            {(!student.skills || student.skills.length === 0) && (
              <span className="text-xs text-slate-500">No skills listed</span>
            )}
          </div>
        </div>
      </div>

      <div className="mt-4 pt-3 border-t border-slate-800 flex items-center justify-between gap-2">
        <div className="flex items-center gap-3 text-xs text-slate-400">
          <span className="inline-flex items-center gap-1">
            <Clock className="w-3.5 h-3.5 text-blue-400" />
            {student.availability_hours} hrs/wk
          </span>
          {isSafeGithub(student.github_url) && (
            <a
              href={student.github_url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1 text-slate-400 hover:text-white transition"
              title="GitHub Profile"
            >
              <Github className="w-3.5 h-3.5" />
            </a>
          )}
          {student.portfolio_url && student.portfolio_url.startsWith("https://") && (
            <a
              href={student.portfolio_url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1 text-slate-400 hover:text-white transition"
              title="Portfolio"
            >
              <ExternalLink className="w-3.5 h-3.5" />
            </a>
          )}
        </div>

        {onInvite && !isSelf && (
          <button
            onClick={() => onInvite(student)}
            className="text-xs font-medium inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-blue-600/20 hover:bg-blue-600/30 text-blue-300 border border-blue-500/30 transition"
          >
            <UserPlus className="w-3.5 h-3.5" />
            {actionLabel}
          </button>
        )}
      </div>
    </div>
  );
}
