import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, CheckCircle2, FolderKanban, GitBranch, Info, Mail, Sparkles, Users } from "lucide-react";
import Layout from "../components/Layout";
import StatusBadge from "../components/StatusBadge";
import { useAuth } from "../context/AuthContext";
import { api } from "../api/client";

export default function DashboardPage() {
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [recs, setRecs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const dash = await api.dashboard();
        if (!active) return;
        setData(dash);

        if (dash.my_projects?.length > 0) {
          const r = await api.recommendations({ project_id: dash.my_projects[0].id, limit: 3 });
          if (active) setRecs(r.recommendations || []);
        }
      } catch {
        // handled cleanly
      } finally {
        if (active) setLoading(false);
      }
    }
    load();
    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return (
      <Layout title="Dashboard">
        <div className="text-sm text-slate-400 animate-pulse">Loading campus dashboard...</div>
      </Layout>
    );
  }

  const stats = data?.stats || {};

  return (
    <Layout title="Dashboard">
      <div className="space-y-6">
        {/* Welcome Banner */}
        <div className="card-surface p-6 bg-gradient-to-r from-blue-950/60 via-[#111827] to-violet-950/50 flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <h2 className="text-xl font-bold text-white">Welcome back, {user?.name}</h2>
            <p className="text-sm text-slate-300 mt-1">
              Scope upcoming projects with AI, spot missing capabilities, and connect with campus builders.
            </p>
          </div>
          <div className="flex flex-wrap gap-3">
            <Link to="/scoper" className="btn-primary">
              <Sparkles className="w-4 h-4" />
              Launch AI Scoper
            </Link>
            <Link to="/builders" className="btn-secondary">
              Browse Builders
            </Link>
          </div>
        </div>

        {/* Demo Data Notice */}
        {data?.demo_notice && (
          <div className="flex items-center gap-2.5 px-4 py-2.5 rounded-lg bg-violet-500/10 border border-violet-500/20 text-xs text-violet-200">
            <Info className="w-4 h-4 text-violet-400 shrink-0" />
            <span>
              <strong>Demonstration Environment:</strong> {data.demo_notice}
            </span>
          </div>
        )}

        {/* First-run guide */}
        <section className="card-surface border-blue-500/30 bg-gradient-to-br from-blue-950/30 via-[#111827] to-violet-950/20 p-5" aria-labelledby="getting-started-title">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
            <div>
              <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-blue-300">Your next steps</p>
              <h3 id="getting-started-title" className="mt-1 text-lg font-bold text-white">Turn your idea into a team</h3>
            </div>
            <Link to="/scoper" className="btn-primary text-xs">
              Start with AI Scoper <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>
          <div className="grid gap-3 md:grid-cols-3">
            {[
              { n: "01", title: "Open AI Project Scoper", text: "Click AI Project Scoper in the sidebar, or use the button above.", to: "/scoper" },
              { n: "02", title: "Describe your project", text: "Enter a title and problem description, then choose Analyze Project. Try an example if you need a starting point.", to: "/scoper" },
              { n: "03", title: "Find your teammates", text: "Save the project to get matched with classmates who fit its roles, then invite your picks.", to: "/smartmatch" },
            ].map((step) => (
              <Link key={step.n} to={step.to} className="group rounded-lg border border-slate-700/80 bg-[#0B1120]/70 p-3.5 transition hover:border-blue-400/60 hover:bg-slate-900/80">
                <div className="mb-2 flex items-center gap-2 text-blue-300">
                  <span className="flex h-6 w-6 items-center justify-center rounded-full bg-blue-500/15 text-[10px] font-bold">{step.n}</span>
                  <CheckCircle2 className="h-3.5 w-3.5 opacity-70" />
                </div>
                <h4 className="text-sm font-semibold text-white">{step.title}</h4>
                <p className="mt-1 text-xs leading-relaxed text-slate-400">{step.text}</p>
              </Link>
            ))}
          </div>
        </section>

        {/* KPI Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            { label: "Registered Builders", val: stats.total_builders ?? 0, icon: Users, color: "text-blue-400" },
            { label: "Available Collaborators", val: stats.available_collaborators ?? 0, icon: GitBranch, color: "text-emerald-400" },
            { label: "Projects Created", val: stats.projects_created ?? 0, icon: FolderKanban, color: "text-violet-400" },
            { label: "Pending Invitations", val: stats.pending_invitations ?? 0, icon: Mail, color: "text-amber-400" },
          ].map(({ label, val, icon: Icon, color }) => (
            <div key={label} className="card-surface p-5 flex items-center justify-between">
              <div>
                <p className="text-xs text-slate-400">{label}</p>
                <p className="text-2xl font-bold text-white mt-1">{val}</p>
              </div>
              <div className="w-10 h-10 rounded-lg bg-slate-800/80 flex items-center justify-center">
                <Icon className={`w-5 h-5 ${color}`} />
              </div>
            </div>
          ))}
        </div>

        {/* Main Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* My Projects & Skill Summary */}
          <div className="lg:col-span-2 space-y-6">
            <div className="card-surface p-5">
              <div className="flex items-center justify-between mb-4">
                <h3 className="font-semibold text-white">My Active Projects</h3>
                <Link to="/projects" className="text-xs text-blue-400 hover:text-blue-300 inline-flex items-center gap-1">
                  View all <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
              {data?.my_projects?.length > 0 ? (
                <div className="space-y-3">
                  {data.my_projects.map((p) => (
                    <div key={p.id} className="p-4 rounded-lg bg-[#0B1120] border border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                      <div>
                        <div className="flex items-center gap-2">
                          <Link to={`/workspace/${p.id}`} className="font-medium text-white hover:text-blue-400">
                            {p.title}
                          </Link>
                          <StatusBadge label={p.status} />
                        </div>
                        <p className="text-xs text-slate-400 mt-1">
                          {p.category} • {p.team_size} member(s) • {p.tasks_completed}/{p.tasks_total} tasks completed
                        </p>
                      </div>
                      <Link to={`/workspace/${p.id}`} className="btn-secondary text-xs py-1.5 px-3 shrink-0">
                        Open Workspace
                      </Link>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-slate-400">No projects yet. Use AI Project Scoper to create one.</p>
              )}
            </div>

            {/* Recommended Collaborators */}
            <div className="card-surface p-5">
              <div className="flex items-center justify-between mb-4">
                <h3 className="font-semibold text-white">SmartMatch Top Collaborators</h3>
                <Link to="/smartmatch" className="text-xs text-blue-400 hover:text-blue-300 inline-flex items-center gap-1">
                  Explore SmartMatch <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
              {recs.length > 0 ? (
                <div className="space-y-3">
                  {recs.map((r) => (
                    <div key={r.student_id} className="p-3.5 rounded-lg bg-[#0B1120] border border-slate-800 flex items-center justify-between gap-3">
                      <div>
                        <div className="flex items-center gap-2">
                          <span className="font-medium text-white text-sm">{r.name}</span>
                          {r.is_demo && <span className="text-[10px] px-1.5 py-0.5 rounded bg-violet-500/15 text-violet-300">Demo</span>}
                        </div>
                        <p className="text-xs text-slate-400 mt-0.5">{r.reason}</p>
                      </div>
                      <div className="text-right shrink-0">
                        <span className="text-sm font-bold text-blue-400">{r.match_score}/100</span>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-slate-400">Create or join a project to receive SmartMatch recommendations.</p>
              )}
            </div>
          </div>

          {/* Right Column: Skill Profile, Recent Builders, Activity */}
          <div className="space-y-6">
            <div className="card-surface p-5">
              <div className="flex items-center justify-between mb-3">
                <h3 className="font-semibold text-white">Your Skill Profile</h3>
                <Link to="/profile" className="text-xs text-blue-400 hover:text-blue-300">Edit</Link>
              </div>
              <div className="flex flex-wrap gap-1.5">
                {(user?.skills || []).map((s) => (
                  <span key={s.name} className="text-xs px-2.5 py-1 rounded-md bg-slate-800 text-slate-200 border border-slate-700">
                    {s.name} ({s.proficiency}/5)
                  </span>
                ))}
                {(!user?.skills || user.skills.length === 0) && (
                  <p className="text-xs text-slate-400">Add your technical skills on My Profile to improve matching.</p>
                )}
              </div>
              <p className="text-[11px] text-slate-500 mt-3">
                Availability: {user?.availability_hours} hrs/wk • Self-declared skills
              </p>
            </div>

            <div className="card-surface p-5">
              <h3 className="font-semibold text-white mb-3">Recently Active Builders</h3>
              <div className="space-y-2.5">
                {(data?.recent_builders || []).map((b) => (
                  <div key={b.id} className="flex items-center justify-between text-xs">
                    <div>
                      <p className="font-medium text-slate-200">{b.name}</p>
                      <p className="text-slate-500">{b.department} • {b.skills.slice(0, 2).join(", ")}</p>
                    </div>
                    <span className="text-slate-400">{b.availability_hours}h/w</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="card-surface p-5">
              <h3 className="font-semibold text-white mb-3">Recent Activity</h3>
              <ul className="space-y-2 text-xs text-slate-300">
                {(data?.recent_activity || []).map((item, idx) => (
                  <li key={idx} className="pb-2 border-b border-slate-800/70 last:border-0">
                    {item}
                  </li>
                ))}
                {(!data?.recent_activity || data.recent_activity.length === 0) && (
                  <li className="text-slate-500">No recent activity recorded yet.</li>
                )}
              </ul>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
}
