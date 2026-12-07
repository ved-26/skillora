import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { FolderKanban, Plus, Sparkles } from "lucide-react";
import Layout from "../components/Layout";
import StatusBadge from "../components/StatusBadge";
import { api } from "../api/client";

export default function MyProjectsPage() {
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({
    title: "",
    description: "",
    category: "Campus Tech",
    complexity: "Intermediate",
    skillsText: "React, Python, FastAPI, SQL",
  });

  const load = () => {
    setLoading(true);
    api
      .listProjects(true)
      .then(setProjects)
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    await api.createProject({
      title: form.title,
      description: form.description,
      category: form.category,
      complexity: form.complexity,
      required_skills: form.skillsText
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean),
    });
    setShowModal(false);
    setForm({ title: "", description: "", category: "Campus Tech", complexity: "Intermediate", skillsText: "React, Python, FastAPI, SQL" });
    load();
  };

  return (
    <Layout title="My Projects">
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <p className="text-sm text-slate-400">Projects you lead or collaborate on.</p>
          <div className="flex gap-3">
            <Link to="/scoper" className="btn-secondary">
              <Sparkles className="w-4 h-4 text-blue-400" />
              Scope with AI
            </Link>
            <button onClick={() => setShowModal(true)} className="btn-primary">
              <Plus className="w-4 h-4" />
              New Project
            </button>
          </div>
        </div>

        {loading ? (
          <div className="text-sm text-slate-400 animate-pulse">Loading projects...</div>
        ) : projects.length === 0 ? (
          <div className="card-surface p-8 text-center text-sm text-slate-400">
            No projects found. Create one or analyze an idea in AI Project Scoper!
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            {projects.map((p) => (
              <div key={p.id} className="card-surface p-5 flex flex-col justify-between gap-4">
                <div>
                  <div className="flex items-start justify-between gap-2">
                    <h3 className="font-semibold text-white text-base flex items-center gap-2">
                      <FolderKanban className="w-4 h-4 text-blue-400 shrink-0" />
                      {p.title}
                    </h3>
                    <StatusBadge label={p.status} />
                  </div>
                  <p className="text-xs text-slate-400 mt-1">
                    {p.category} • {p.complexity} • {p.team_members.length} team member(s)
                  </p>
                  <p className="text-sm text-slate-300 mt-3 line-clamp-2">{p.description}</p>
                  <div className="flex flex-wrap gap-1.5 mt-3">
                    {p.required_skills.slice(0, 6).map((s) => (
                      <span key={s} className="text-[11px] px-2 py-0.5 rounded bg-slate-800 text-slate-200 border border-slate-700">
                        {s}
                      </span>
                    ))}
                  </div>
                </div>
                <div className="pt-3 border-t border-slate-800 flex items-center justify-between gap-2">
                  <Link to={`/smartmatch?projectId=${p.id}`} className="text-xs text-violet-400 hover:text-violet-300">
                    Find Collaborators →
                  </Link>
                  <Link to={`/workspace/${p.id}`} className="btn-secondary text-xs py-1.5 px-3">
                    Open Workspace
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}

        {showModal && (
          <div className="fixed inset-0 z-50 bg-black/70 flex items-center justify-center p-4">
            <div className="card-surface w-full max-w-lg p-6">
              <h3 className="text-lg font-bold text-white mb-4">Create New Project</h3>
              <form onSubmit={handleCreate} className="space-y-3.5">
                <input
                  className="input-dark"
                  required
                  placeholder="Project Title"
                  value={form.title}
                  onChange={(e) => setForm({ ...form, title: e.target.value })}
                />
                <textarea
                  className="input-dark"
                  rows={3}
                  required
                  minLength={10}
                  placeholder="Project Description"
                  value={form.description}
                  onChange={(e) => setForm({ ...form, description: e.target.value })}
                />
                <input
                  className="input-dark"
                  placeholder="Required Skills (comma-separated)"
                  value={form.skillsText}
                  onChange={(e) => setForm({ ...form, skillsText: e.target.value })}
                />
                <div className="flex justify-end gap-2 pt-2">
                  <button type="button" onClick={() => setShowModal(false)} className="btn-secondary">Cancel</button>
                  <button type="submit" className="btn-primary">Create</button>
                </div>
              </form>
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
}