import React, { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { Plus, Users } from "lucide-react";
import Layout from "../components/Layout";
import StatusBadge from "../components/StatusBadge";
import { api } from "../api/client";

export default function WorkspacePage() {
  const { projectId } = useParams();
  const navigate = useNavigate();
  const [projects, setProjects] = useState([]);
  const [project, setProject] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [newTask, setNewTask] = useState({ title: "", description: "", assigned_to: "" });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    api.listProjects(true).then((list) => {
      setProjects(list);
      if (!projectId && list.length > 0) {
        navigate(`/workspace/${list[0].id}`, { replace: true });
      } else if (list.length === 0) {
        setLoading(false);
      }
    });
  }, [projectId, navigate]);

  const loadWorkspace = async (pid) => {
    setLoading(true);
    setError("");
    try {
      const [proj, tList] = await Promise.all([api.getProject(pid), api.listTasks(pid)]);
      setProject(proj);
      setTasks(tList);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (projectId) loadWorkspace(projectId);
  }, [projectId]);

  const handleAddTask = async (e) => {
    e.preventDefault();
    if (!newTask.title.trim()) return;
    try {
      await api.createTask(project.id, {
        title: newTask.title,
        description: newTask.description,
        assigned_to: newTask.assigned_to ? Number(newTask.assigned_to) : null,
      });
      setNewTask({ title: "", description: "", assigned_to: "" });
      loadWorkspace(project.id);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleStatusChange = async (taskId, status) => {
    try {
      const updated = await api.updateTask(taskId, { status });
      setTasks((prev) => prev.map((t) => (t.id === taskId ? updated : t)));
    } catch (err) {
      setError(err.message);
    }
  };

  const completedCount = tasks.filter((t) => t.status === "Completed").length;
  const progressPct = tasks.length > 0 ? Math.round((completedCount / tasks.length) * 100) : 0;

  return (
    <Layout title="Team Workspace">
      <div className="space-y-6">
        {projects.length > 0 && (
          <div className="flex items-center justify-between gap-3">
            <select
              className="input-dark max-w-sm"
              value={projectId || ""}
              onChange={(e) => navigate(`/workspace/${e.target.value}`)}
            >
              {projects.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.title}
                </option>
              ))}
            </select>
          </div>
        )}

        {error && (
          <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs">
            {error}
          </div>
        )}

        {loading ? (
          <div className="text-sm text-slate-400 animate-pulse">Loading workspace...</div>
        ) : !project ? (
          <div className="card-surface p-8 text-center text-sm text-slate-400">
            Create or join a project to access your Team Workspace.
          </div>
        ) : (
          <>
            <div className="card-surface p-6">
              <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div>
                  <h2 className="text-xl font-bold text-white">{project.title}</h2>
                  <p className="text-sm text-slate-300 mt-1">{project.description}</p>
                </div>
                <div className="text-right shrink-0">
                  <div className="text-2xl font-bold text-emerald-400">{progressPct}%</div>
                  <div className="text-xs text-slate-400">
                    {completedCount}/{tasks.length} tasks done
                  </div>
                </div>
              </div>
              <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden mt-4">
                <div
                  className="h-full bg-gradient-to-r from-blue-500 to-emerald-500 transition-all"
                  style={{ width: `${progressPct}%` }}
                />
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              {/* Team Members */}
              <div className="card-surface p-5 space-y-3">
                <h3 className="font-semibold text-white flex items-center gap-2">
                  <Users className="w-4 h-4 text-blue-400" />
                  Team Members ({project.team_members.length})
                </h3>
                {project.team_members.map((m) => (
                  <div key={m.id} className="p-3 rounded-lg bg-[#0B1120] border border-slate-800">
                    <p className="text-sm font-medium text-white">{m.name}</p>
                    <p className="text-xs text-blue-400">{m.assigned_role}</p>
                  </div>
                ))}
              </div>

              {/* Tasks */}
              <div className="lg:col-span-2 space-y-4">
                <form onSubmit={handleAddTask} className="card-surface p-4 grid grid-cols-1 sm:grid-cols-4 gap-3">
                  <input
                    className="input-dark sm:col-span-2"
                    required
                    placeholder="New task title..."
                    value={newTask.title}
                    onChange={(e) => setNewTask({ ...newTask, title: e.target.value })}
                  />
                  <select
                    className="input-dark"
                    value={newTask.assigned_to}
                    onChange={(e) => setNewTask({ ...newTask, assigned_to: e.target.value })}
                  >
                    <option value="">Unassigned</option>
                    {project.team_members.map((m) => (
                      <option key={m.user_id} value={m.user_id}>
                        {m.name}
                      </option>
                    ))}
                  </select>
                  <button type="submit" className="btn-primary">
                    <Plus className="w-4 h-4" />
                    Add Task
                  </button>
                </form>

                <div className="card-surface p-5 space-y-3">
                  <h3 className="font-semibold text-white">Project Tasks</h3>
                  {tasks.length === 0 ? (
                    <p className="text-sm text-slate-400">No tasks added yet.</p>
                  ) : (
                    tasks.map((t) => (
                      <div
                        key={t.id}
                        className="p-4 rounded-lg bg-[#0B1120] border border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                      >
                        <div>
                          <div className="flex items-center gap-2">
                            <span className="font-medium text-sm text-white">{t.title}</span>
                            <StatusBadge label={t.status} />
                          </div>
                          {t.description && <p className="text-xs text-slate-400 mt-1">{t.description}</p>}
                          <p className="text-[11px] text-slate-500 mt-1">
                            Assignee: {t.assignee_name || "Unassigned"}
                          </p>
                        </div>

                        <select
                          className="input-dark sm:w-36 text-xs py-1.5"
                          value={t.status}
                          onChange={(e) => handleStatusChange(t.id, e.target.value)}
                        >
                          <option>To Do</option>
                          <option>In Progress</option>
                          <option>Completed</option>
                        </select>
                      </div>
                    ))
                  )}
                </div>
              </div>
            </div>
          </>
        )}
      </div>
    </Layout>
  );
}