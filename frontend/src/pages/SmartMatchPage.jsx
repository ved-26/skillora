import React, { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { CheckCircle2, GitBranch, Info, Send } from "lucide-react";
import Layout from "../components/Layout";
import { api } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function SmartMatchPage() {
  const { user } = useAuth();
  const [searchParams] = useSearchParams();
  const [projects, setProjects] = useState([]);
  const [selectedProjectId, setSelectedProjectId] = useState(searchParams.get("projectId") || "");
  const [customSkills, setCustomSkills] = useState("Python, React, FastAPI, SQL, UI/UX, Machine Learning");
  const [complexity, setComplexity] = useState("Intermediate");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [toast, setToast] = useState({ type: "", text: "" });

  useEffect(() => {
    api
      .listProjects(true)
      .then((list) => {
        setProjects(list);
        const paramId = searchParams.get("projectId");
        const initial = list.find((p) => String(p.id) === String(paramId)) || list[0];
        if (initial) {
          setSelectedProjectId(String(initial.id));
          setCustomSkills((initial.required_skills || []).join(", "));
          setComplexity(initial.complexity || "Intermediate");
        }
      })
      .catch(() => {});
  }, [searchParams]);

  const runSmartMatch = async (projId = selectedProjectId) => {
    setLoading(true);
    setToast({ type: "", text: "" });
    try {
      const payload = projId
        ? { project_id: Number(projId), limit: 8 }
        : {
            title: "Custom Project",
            description: `Project requiring ${customSkills}`,
            complexity,
            required_skills: customSkills
              .split(",")
              .map((s) => s.trim())
              .filter(Boolean),
            team_member_ids: user?.id ? [user.id] : [],
            limit: 8,
          };
      const res = await api.recommendations(payload);
      setResult(res);
    } catch (err) {
      setToast({ type: "error", text: err.message || "Matching failed" });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (selectedProjectId) {
      runSmartMatch(selectedProjectId);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedProjectId]);

  const sendInvite = async (candidate) => {
    if (!selectedProjectId) {
      setToast({ type: "error", text: "Select or create a project first to send an invitation." });
      return;
    }
    try {
      await api.sendInvitation({
        receiver_id: candidate.student_id,
        project_id: Number(selectedProjectId),
        proposed_role: candidate.preferred_roles?.[0] || "Collaborator",
        message: `SmartMatch recommended you (${candidate.match_score}/100): ${candidate.reason}`,
      });
      setToast({ type: "success", text: `Invitation sent to ${candidate.name}!` });
    } catch (err) {
      setToast({ type: "error", text: err.message });
    }
  };

  return (
    <Layout title="SmartMatch – AI Teammate Recommendation">
      <div className="space-y-6">
        <div className="card-surface p-6 space-y-4">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <h2 className="text-lg font-bold text-white flex items-center gap-2">
                <GitBranch className="w-5 h-5 text-violet-400" />
                Explainable Collaborator Matching
              </h2>
              <p className="text-xs text-slate-400 mt-1">
                Formula: (0.50 × Missing Skill Coverage) + (0.20 × Availability) + (0.15 × Experience) + (0.15 × Interest)
              </p>
            </div>
            <div className="flex items-center gap-3">
              <select
                className="input-dark md:w-72"
                value={selectedProjectId}
                onChange={(e) => setSelectedProjectId(e.target.value)}
              >
                <option value="">Custom Skill Query (No Project)</option>
                {projects.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.title}
                  </option>
                ))}
              </select>
              <button onClick={() => runSmartMatch()} disabled={loading} className="btn-primary shrink-0">
                {loading ? "Matching..." : "Find Matches"}
              </button>
            </div>
          </div>

          {!selectedProjectId && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              <input
                className="input-dark md:col-span-2"
                value={customSkills}
                onChange={(e) => setCustomSkills(e.target.value)}
                placeholder="Required skills (comma-separated)"
              />
              <select
                className="input-dark"
                value={complexity}
                onChange={(e) => setComplexity(e.target.value)}
              >
                <option>Beginner</option>
                <option>Intermediate</option>
                <option>Advanced</option>
              </select>
            </div>
          )}
        </div>

        {toast.text && (
          <div
            className={`p-3 rounded-lg border text-sm flex items-center gap-2 ${
              toast.type === "success"
                ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-300"
                : "bg-rose-500/10 border-rose-500/30 text-rose-300"
            }`}
          >
            <CheckCircle2 className="w-4 h-4 shrink-0" />
            {toast.text}
          </div>
        )}

        {result && (
          <div className="space-y-4">
            <div className="p-3.5 rounded-lg bg-blue-500/10 border border-blue-500/20 text-xs text-blue-200 flex items-start gap-2.5">
              <Info className="w-4 h-4 text-blue-400 shrink-0 mt-0.5" />
              <div>
                <span>{result.message}</span>
                {result.gap_summary?.missing_skills?.length > 0 && (
                  <p className="mt-1 text-slate-300">
                    Prioritizing missing skills:{" "}
                    <strong>{result.gap_summary.missing_skills.join(", ")}</strong>
                  </p>
                )}
                <p className="mt-1 text-slate-400">{result.disclaimer}</p>
              </div>
            </div>

            {result.recommendations.length === 0 ? (
              <div className="card-surface p-8 text-center text-sm text-slate-400">
                No compatible candidates found for the current missing skill criteria.
              </div>
            ) : (
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
                {result.recommendations.map((rec) => (
                  <div key={rec.student_id} className="card-surface p-5 flex flex-col justify-between gap-4">
                    <div>
                      <div className="flex items-start justify-between gap-3">
                        <div>
                          <div className="flex items-center gap-2">
                            <h3 className="font-semibold text-white text-base">{rec.name}</h3>
                            {rec.is_demo && (
                              <span className="text-[10px] px-1.5 py-0.5 rounded bg-violet-500/15 text-violet-300 border border-violet-500/30">
                                Demo Profile
                              </span>
                            )}
                          </div>
                          <p className="text-xs text-slate-400">
                            {rec.department} • {rec.year} • {rec.availability_hours} hrs/wk
                          </p>
                        </div>
                        <div className="text-right">
                          <div className="text-xl font-bold text-blue-400">{rec.match_score}/100</div>
                          <div className="text-[10px] text-slate-500 uppercase">Match Score</div>
                        </div>
                      </div>

                      <p className="mt-3 text-xs text-slate-200 bg-[#0B1120] p-3 rounded-lg border border-slate-800">
                        {rec.reason}
                      </p>

                      {rec.contributed_skills?.length > 0 && (
                        <div className="mt-3">
                          <span className="text-[11px] text-emerald-400 font-medium">
                            Contributes Missing/Target Skills:
                          </span>
                          <div className="flex flex-wrap gap-1.5 mt-1">
                            {rec.contributed_skills.map((cs) => (
                              <span
                                key={cs.skill}
                                className="text-xs px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-300 border border-emerald-500/30"
                              >
                                {cs.skill} ({cs.proficiency}/5)
                              </span>
                            ))}
                          </div>
                        </div>
                      )}

                      {/* Transparent 4-Component Breakdown */}
                      <div className="mt-4 grid grid-cols-4 gap-2 text-center">
                        {[
                          ["Skill (50%)", rec.score_breakdown.skill_coverage],
                          ["Avail (20%)", rec.score_breakdown.availability],
                          ["Exp (15%)", rec.score_breakdown.experience],
                          ["Interest (15%)", rec.score_breakdown.interest],
                        ].map(([lbl, val]) => (
                          <div key={lbl} className="p-2 rounded bg-[#0B1120] border border-slate-800">
                            <div className="text-[10px] text-slate-400">{lbl}</div>
                            <div className="text-xs font-semibold text-white mt-0.5">{val}</div>
                          </div>
                        ))}
                      </div>
                    </div>

                    <div className="pt-3 border-t border-slate-800 flex justify-end">
                      <button
                        onClick={() => sendInvite(rec)}
                        disabled={!selectedProjectId}
                        className="btn-primary text-xs py-2"
                      >
                        <Send className="w-3.5 h-3.5" />
                        Send Collaboration Request
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </Layout>
  );
}