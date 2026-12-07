import React, { useEffect, useState } from "react";
import { AlertCircle, CheckCircle2, PieChart } from "lucide-react";
import {
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
} from "recharts";
import Layout from "../components/Layout";
import { api } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function SkillGapPage() {
  const { user } = useAuth();
  const [students, setStudents] = useState([]);
  const [projects, setProjects] = useState([]);
  const [selectedProjectId, setSelectedProjectId] = useState("");
  const [requiredSkillsText, setRequiredSkillsText] = useState(
    "Python, React, FastAPI, SQL, UI/UX, Machine Learning"
  );
  const [selectedMemberIds, setSelectedMemberIds] = useState([]);
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    api.listStudents().then(setStudents).catch(() => {});
    api.listProjects(false).then(setProjects).catch(() => {});
    if (user?.id) {
      setSelectedMemberIds([user.id]);
    }
  }, [user]);

  const handleLoadProject = (projectId) => {
    setSelectedProjectId(projectId);
    const proj = projects.find((p) => String(p.id) === String(projectId));
    if (proj) {
      setRequiredSkillsText((proj.required_skills || []).join(", "));
      const memberIds = (proj.team_members || []).map((m) => m.user_id);
      setSelectedMemberIds(memberIds.length > 0 ? memberIds : user?.id ? [user.id] : []);
    }
  };

  const toggleMember = (id) => {
    setSelectedMemberIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
  };

  const runAnalysis = async () => {
    const reqSkills = requiredSkillsText
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);
    if (reqSkills.length === 0) {
      setError("Please enter at least one required skill.");
      return;
    }
    setError("");
    setLoading(true);
    try {
      const res = await api.skillGap({
        required_skills: reqSkills,
        required_roles: [],
        team_member_ids: selectedMemberIds,
      });
      setReport(res);
    } catch (err) {
      setError(err.message || "Failed to analyze skill gap");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (selectedMemberIds.length > 0) {
      runAnalysis();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedMemberIds.length]);

  return (
    <Layout title="Skill Gap Analyzer">
      <div className="space-y-6">
        <div className="card-surface p-6 space-y-4">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
            <div>
              <h2 className="text-lg font-bold text-white flex items-center gap-2">
                <PieChart className="w-5 h-5 text-blue-400" />
                Compare Team Skills vs Project Requirements
              </h2>
              <p className="text-xs text-slate-400 mt-0.5">
                All percentages and gaps are calculated live from actual SQLite student skill records.
              </p>
            </div>
            <select
              className="input-dark md:w-72"
              value={selectedProjectId}
              onChange={(e) => handleLoadProject(e.target.value)}
            >
              <option value="">Load from saved project (optional)...</option>
              {projects.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.title}
                </option>
              ))}
            </select>
          </div>

          {error && (
            <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-center gap-2">
              <AlertCircle className="w-4 h-4 shrink-0" />
              {error}
            </div>
          )}

          <div>
            <label className="block text-xs text-slate-400 mb-1">
              Required Project Skills (comma-separated)
            </label>
            <input
              className="input-dark"
              value={requiredSkillsText}
              onChange={(e) => setRequiredSkillsText(e.target.value)}
            />
          </div>

          <div>
            <label className="block text-xs text-slate-400 mb-2">
              Select Current Team Members ({selectedMemberIds.length} selected)
            </label>
            <div className="flex flex-wrap gap-2 max-h-40 overflow-y-auto p-2 rounded-lg bg-[#0B1120] border border-slate-800">
              {students.map((st) => {
                const active = selectedMemberIds.includes(st.id);
                return (
                  <button
                    type="button"
                    key={st.id}
                    onClick={() => toggleMember(st.id)}
                    className={`text-xs px-3 py-1.5 rounded-lg border transition ${
                      active
                        ? "bg-blue-600/25 border-blue-500 text-blue-200"
                        : "bg-slate-900 border-slate-700 text-slate-400 hover:text-white"
                    }`}
                  >
                    {st.name} {st.id === user?.id ? "(You)" : ""}
                  </button>
                );
              })}
            </div>
          </div>

          <div className="flex justify-end">
            <button onClick={runAnalysis} disabled={loading} className="btn-primary">
              {loading ? "Calculating..." : "Analyze Team Skill Gap"}
            </button>
          </div>
        </div>

        {report && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Coverage Summary + Progress Bars */}
            <div className="lg:col-span-2 space-y-6">
              <div className="card-surface p-6">
                <div className="flex items-center justify-between mb-2">
                  <h3 className="font-semibold text-white">Overall Team Skill Coverage</h3>
                  <span className="text-2xl font-bold text-blue-400">
                    {report.coverage_percentage}%
                  </span>
                </div>
                <div className="w-full h-3 bg-slate-800 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-gradient-to-r from-blue-500 to-violet-500 transition-all duration-300"
                    style={{ width: `${report.coverage_percentage}%` }}
                  />
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mt-6">
                  {/* Covered */}
                  <div className="p-4 rounded-lg bg-[#0B1120] border border-emerald-500/20">
                    <h4 className="text-xs font-semibold text-emerald-400 uppercase tracking-wider mb-2 flex items-center gap-1.5">
                      <CheckCircle2 className="w-4 h-4" />
                      Covered Skills ({report.covered_skills.length})
                    </h4>
                    <div className="space-y-1.5 text-xs">
                      {report.covered_skills.map((c) => (
                        <div key={c.skill} className="flex justify-between text-slate-200">
                          <span>{c.skill}</span>
                          <span className="text-slate-400">{c.holders.join(", ")}</span>
                        </div>
                      ))}
                      {report.covered_skills.length === 0 && (
                        <p className="text-slate-500">No required skills strongly covered yet.</p>
                      )}
                    </div>
                  </div>

                  {/* Missing */}
                  <div className="p-4 rounded-lg bg-[#0B1120] border border-rose-500/20">
                    <h4 className="text-xs font-semibold text-rose-400 uppercase tracking-wider mb-2 flex items-center gap-1.5">
                      <AlertCircle className="w-4 h-4" />
                      Missing Skills ({report.missing_skills.length})
                    </h4>
                    <div className="flex flex-wrap gap-1.5">
                      {report.missing_skills.map((m) => (
                        <span
                          key={m}
                          className="text-xs px-2.5 py-1 rounded bg-rose-500/15 text-rose-300 border border-rose-500/30"
                        >
                          {m}
                        </span>
                      ))}
                      {report.missing_skills.length === 0 && (
                        <p className="text-xs text-emerald-400">All required skills are covered!</p>
                      )}
                    </div>
                  </div>
                </div>

                {/* Partial & Redundant */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mt-4">
                  <div className="p-4 rounded-lg bg-[#0B1120] border border-amber-500/20 text-xs">
                    <h4 className="font-semibold text-amber-300 mb-2">
                      Partially Covered ({report.partially_covered_skills.length})
                    </h4>
                    {report.partially_covered_skills.map((p) => (
                      <div key={p.skill} className="text-slate-300 mb-1">
                        {p.skill} — {p.holders.join(", ")} (level {p.max_proficiency}/5)
                      </div>
                    ))}
                    {report.partially_covered_skills.length === 0 && (
                      <p className="text-slate-500">None</p>
                    )}
                  </div>

                  <div className="p-4 rounded-lg bg-[#0B1120] border border-slate-800 text-xs">
                    <h4 className="font-semibold text-slate-300 mb-2">
                      Redundant Overlap ({report.redundant_skills.length})
                    </h4>
                    {report.redundant_skills.map((r) => (
                      <div key={r.skill} className="text-slate-400 mb-1">
                        {r.skill}: {r.count} members ({r.holders.join(", ")})
                      </div>
                    ))}
                    {report.redundant_skills.length === 0 && (
                      <p className="text-slate-500">No redundant skill overlap.</p>
                    )}
                  </div>
                </div>
              </div>
            </div>

            {/* Category Radar Chart */}
            <div className="card-surface p-5 flex flex-col">
              <h3 className="font-semibold text-white mb-2">Domain Coverage Radar</h3>
              <p className="text-xs text-slate-400 mb-4">
                Coverage percentage across technical categories.
              </p>
              <div className="h-64 w-full">
                {report.category_breakdown.length > 0 ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <RadarChart data={report.category_breakdown}>
                      <PolarGrid stroke="#334155" />
                      <PolarAngleAxis dataKey="category" tick={{ fill: "#94A3B8", fontSize: 11 }} />
                      <PolarRadiusAxis domain={[0, 100]} tick={{ fill: "#64748B", fontSize: 10 }} />
                      <Radar
                        name="Coverage %"
                        dataKey="coverage"
                        stroke="#3B82F6"
                        fill="#8B5CF6"
                        fillOpacity={0.45}
                      />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: "#0F172A",
                          borderColor: "#334155",
                          color: "#F8FAFC",
                          fontSize: "12px",
                        }}
                      />
                    </RadarChart>
                  </ResponsiveContainer>
                ) : (
                  <div className="h-full flex items-center justify-center text-xs text-slate-500">
                    Not enough categories for radar view.
                  </div>
                )}
              </div>

              <div className="mt-4 space-y-2">
                {report.category_breakdown.map((cat) => (
                  <div key={cat.category} className="text-xs">
                    <div className="flex justify-between text-slate-300 mb-1">
                      <span>{cat.category}</span>
                      <span>{cat.coverage}%</span>
                    </div>
                    <div className="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-blue-500"
                        style={{ width: `${cat.coverage}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
}