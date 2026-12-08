import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { AlertTriangle, CheckCircle2, Cpu, FolderPlus, Layers, Sparkles } from "lucide-react";
import Layout from "../components/Layout";
import { api } from "../api/client";

const SAMPLE_PROMPTS = [
  {
    title: "Campus Skill-Swap & Team Matchmaker",
    category: "Campus Tech",
    statement:
      "Build a campus web application for students who struggle to find hackathon teammates outside their immediate friend group. Students create builder profiles with React, Python, machine learning, and UI/UX skills, GitHub projects, interests, and weekly availability. An AI Project Scoper suggests a complementary three-person role split and matches each skill gap with available classmates.",
  },
  {
    title: "Campus Energy & Water IoT Monitor",
    category: "Campus Sustainability",
    statement:
      "Create a smart campus sustainability dashboard that ingests Arduino IoT electricity and water sensor telemetry via FastAPI, stores logs in SQL, and visualizes hostel anomalies in React.",
  },
  {
    title: "Peer Study & Syllabus NLP Assistant",
    category: "EdTech",
    statement:
      "Develop an NLP web portal for students to upload course notes, search concepts with TF-IDF and semantic similarity, and collaborate with UI/UX accessibility.",
  },
];

export default function ProjectScoperPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    title: "",
    problem_statement: "",
    category: "Campus Tech",
    complexity: "Intermediate",
  });
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [savedMsg, setSavedMsg] = useState("");

  const handleAnalyze = async (e) => {
    e.preventDefault();
    setError("");
    setSavedMsg("");
    setLoading(true);
    try {
      const res = await api.analyzeProject(form);
      setAnalysis(res);
    } catch (err) {
      setError(err.message || "Analysis failed");
    } finally {
      setLoading(false);
    }
  };

  const handleSaveProject = async () => {
    if (!analysis) return;
    setSaving(true);
    setError("");
    try {
      const created = await api.createProject({
        title: form.title,
        description: form.problem_statement,
        category: form.category,
        complexity: form.complexity,
        required_skills: analysis.required_skills,
        analysis_json: analysis,
        initial_tasks: analysis.task_breakdown,
      });
      setSavedMsg("Project saved with AI roles & tasks!");
      setTimeout(() => navigate(`/smartmatch?projectId=${created.id}`), 800);
    } catch (err) {
      setError(err.message || "Could not save project");
    } finally {
      setSaving(false);
    }
  };

  return (
    <Layout title="AI Project Scoper">
      <div className="space-y-6">
        {/* Input Form */}
        <div className="card-surface p-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-4">
            <div>
              <h2 className="text-lg font-bold text-white flex items-center gap-2">
                <Sparkles className="w-5 h-5 text-blue-400" />
                Describe Your Project Idea
              </h2>
              <p className="text-xs text-slate-400 mt-0.5">
                Powered by Python TF-IDF similarity & rule-based NLP skill/role extraction.
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <span className="mr-1 inline-flex items-center gap-1 text-[10px] font-semibold uppercase tracking-wider text-amber-300">
                <Sparkles className="h-3.5 w-3.5" /> Try a demo
              </span>
              {SAMPLE_PROMPTS.map((sp, i) => (
                <button
                  key={i}
                  type="button"
                  onClick={() =>
                    setForm({
                      ...form,
                      title: sp.title,
                      category: sp.category,
                      problem_statement: sp.statement,
                    })
                  }
                  className={i === 0
                    ? "relative rounded-lg border border-violet-300/70 bg-gradient-to-r from-blue-600 to-violet-600 px-3 py-2 text-xs font-semibold text-white shadow-lg shadow-violet-950/30 ring-2 ring-violet-400/20 transition hover:from-blue-500 hover:to-violet-500"
                    : "rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1.5 text-xs text-slate-300 transition hover:bg-slate-700"}
                >
                  {i === 0 ? "✨ Start with Example 1 · Campus Team Matchmaker" : `Example ${i + 1}: ${sp.category}`}
                </button>
              ))}
            </div>
          </div>

          {error && (
            <div className="mb-4 p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs">
              {error}
            </div>
          )}

          <form onSubmit={handleAnalyze} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-xs text-slate-400 mb-1">Project Title</label>
                <input
                  className="input-dark"
                  required
                  value={form.title}
                  onChange={(e) => setForm({ ...form, title: e.target.value })}
                  placeholder="e.g. CarePulse Campus Triage"
                />
              </div>
              <div>
                <label className="block text-xs text-slate-400 mb-1">Category</label>
                <select
                  className="input-dark"
                  value={form.category}
                  onChange={(e) => setForm({ ...form, category: e.target.value })}
                >
                  <option>Campus Tech</option>
                  <option>Healthcare AI</option>
                  <option>EdTech</option>
                  <option>Campus Sustainability</option>
                  <option>FinTech</option>
                  <option>Civic & Safety</option>
                </select>
              </div>
              <div>
                <label className="block text-xs text-slate-400 mb-1">Preferred Complexity</label>
                <select
                  className="input-dark"
                  value={form.complexity}
                  onChange={(e) => setForm({ ...form, complexity: e.target.value })}
                >
                  <option>Beginner</option>
                  <option>Intermediate</option>
                  <option>Advanced</option>
                </select>
              </div>
            </div>

            <div>
              <label className="block text-xs text-slate-400 mb-1">Problem Statement / Project Description</label>
              <textarea
                rows={4}
                required
                className="input-dark"
                value={form.problem_statement}
                onChange={(e) => setForm({ ...form, problem_statement: e.target.value })}
                placeholder="Paste your problem statement here..."
              />
            </div>

            <div className="flex justify-end">
              <button type="submit" disabled={loading} className="btn-primary px-6">
                <Cpu className="w-4 h-4" />
                {loading ? "Analyzing with NLP Engine..." : "Analyze Project"}
              </button>
            </div>
          </form>
        </div>

        {/* Structured AI Results */}
        {analysis && (
          <div className="space-y-6">
            {analysis.is_ambiguous && analysis.ambiguity_notes?.length > 0 && (
              <div className="p-4 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-200 text-sm">
                <div className="flex items-center gap-2 font-semibold mb-1">
                  <AlertTriangle className="w-4 h-4 text-amber-400" />
                  Clarification Needed for Ambiguous Input
                </div>
                <ul className="list-disc list-inside text-xs space-y-1 text-amber-200/90">
                  {analysis.ambiguity_notes.map((n, i) => (
                    <li key={i}>{n}</li>
                  ))}
                </ul>
              </div>
            )}

            {savedMsg && (
              <div className="p-3.5 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 text-sm flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4" />
                {savedMsg}
              </div>
            )}

            {/* Summary & Save Action */}
            <div className="card-surface p-6 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
              <div>
                <span className="text-xs font-medium text-blue-400">
                  {analysis.nlp_metadata?.matched_domain} • Similarity {analysis.nlp_metadata?.domain_similarity_score}
                </span>
                <h3 className="text-lg font-bold text-white mt-1">{analysis.project_title}</h3>
                <p className="text-sm text-slate-300 mt-1">{analysis.summary}</p>
              </div>
              <button onClick={handleSaveProject} disabled={saving} className="btn-primary shrink-0">
                <FolderPlus className="w-4 h-4" />
                {saving ? "Saving..." : "Save Project & Find Teammates"}
              </button>
            </div>

            {/* Required Skills & Tech Stack */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="card-surface p-5">
                <h4 className="font-semibold text-white mb-3">Extracted & Inferred Required Skills</h4>
                <div className="flex flex-wrap gap-2">
                  {analysis.required_skills.map((sk) => (
                    <span key={sk} className="text-xs px-2.5 py-1 rounded-md bg-blue-500/15 text-blue-300 border border-blue-500/30">
                      {sk}
                    </span>
                  ))}
                </div>
                <p className="text-[11px] text-slate-500 mt-3">
                  Explicitly detected: {analysis.explicit_skills_detected.join(", ") || "None"} | TF-IDF inferred:{" "}
                  {analysis.inferred_skills_tfidf.join(", ") || "None"}
                </p>
              </div>

              <div className="card-surface p-5">
                <h4 className="font-semibold text-white mb-3">Recommended Technology Stack</h4>
                <div className="space-y-2">
                  {Object.entries(analysis.recommended_tech_stack).map(([layer, items]) => (
                    <div key={layer} className="flex items-center justify-between text-xs border-b border-slate-800/70 pb-1.5 last:border-0">
                      <span className="text-slate-400 font-medium">{layer}</span>
                      <span className="text-slate-200">{items.join(", ")}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Suggested Team Roles */}
            <div className="card-surface p-6">
              <h4 className="font-semibold text-white mb-4">Suggested Team Roles & Responsibilities</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {analysis.suggested_roles.map((role) => (
                  <div key={role.role} className="p-4 rounded-lg bg-[#0B1120] border border-slate-800">
                    <h5 className="font-semibold text-blue-300 text-sm">{role.role}</h5>
                    <div className="flex flex-wrap gap-1.5 mt-2">
                      {role.skills.map((s) => (
                        <span key={s} className="text-[11px] px-2 py-0.5 rounded bg-slate-800 text-slate-200">
                          {s}
                        </span>
                      ))}
                    </div>
                    <ul className="mt-3 space-y-1 text-xs text-slate-400 list-disc list-inside">
                      {role.responsibilities.map((resp, idx) => (
                        <li key={idx}>{resp}</li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </div>

            {/* Modules, Tasks & Roadmap */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="card-surface p-5">
                <h4 className="font-semibold text-white mb-3 flex items-center gap-2">
                  <Layers className="w-4 h-4 text-violet-400" />
                  Project Modules & Task Breakdown
                </h4>
                <div className="flex flex-wrap gap-1.5 mb-4">
                  {analysis.project_modules.map((m) => (
                    <span key={m} className="text-xs px-2.5 py-1 rounded bg-violet-500/15 text-violet-300 border border-violet-500/30">
                      {m}
                    </span>
                  ))}
                </div>
                <div className="space-y-2.5">
                  {analysis.task_breakdown.map((t, i) => (
                    <div key={i} className="p-3 rounded-lg bg-[#0B1120] border border-slate-800 text-xs">
                      <div className="flex items-center justify-between">
                        <span className="font-medium text-white">{t.title}</span>
                        <span className="text-blue-400">{t.role}</span>
                      </div>
                      <p className="text-slate-400 mt-1">{t.description}</p>
                    </div>
                  ))}
                </div>
              </div>

              <div className="space-y-6">
                <div className="card-surface p-5">
                  <h4 className="font-semibold text-white mb-3">Suggested Development Roadmap</h4>
                  <div className="space-y-3">
                    {analysis.development_roadmap.map((step) => (
                      <div key={step.phase} className="p-3 rounded-lg bg-[#0B1120] border border-slate-800 text-xs">
                        <div className="flex items-center justify-between font-medium text-slate-200">
                          <span>{step.phase}</span>
                          <span className="text-violet-400">{step.duration}</span>
                        </div>
                        <p className="text-slate-400 mt-1">{step.focus}</p>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Initial Team Skill Gap */}
                <div className="card-surface p-5">
                  <h4 className="font-semibold text-white mb-2">Your Current Skill Gap Snapshot</h4>
                  <p className="text-xs text-slate-400 mb-3">
                    Coverage with you on the team:{" "}
                    <strong className="text-blue-400">{analysis.skill_gap_report?.coverage_percentage}%</strong>
                  </p>
                  <div className="text-xs space-y-2">
                    <div>
                      <span className="text-emerald-400 font-medium">Covered: </span>
                      <span className="text-slate-300">
                        {analysis.skill_gap_report?.covered_skills.map((c) => c.skill).join(", ") || "None yet"}
                      </span>
                    </div>
                    <div>
                      <span className="text-rose-400 font-medium">Missing: </span>
                      <span className="text-slate-300">
                        {analysis.skill_gap_report?.missing_skills.join(", ") || "None"}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
}
