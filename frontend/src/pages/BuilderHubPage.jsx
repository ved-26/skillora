import React, { useEffect, useState } from "react";
import { Search, Users } from "lucide-react";
import Layout from "../components/Layout";
import StudentCard from "../components/StudentCard";
import { api } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function BuilderHubPage() {
  const { user } = useAuth();
  const [students, setStudents] = useState([]);
  const [projects, setProjects] = useState([]);
  const [filters, setFilters] = useState({ q: "", skill: "", role: "" });
  const [loading, setLoading] = useState(true);
  const [inviteModal, setInviteModal] = useState(null);
  const [inviteForm, setInviteForm] = useState({ project_id: "", proposed_role: "Collaborator", message: "" });
  const [toast, setToast] = useState({ type: "", text: "" });

  const fetchStudents = async (params = {}) => {
    setLoading(true);
    try {
      const hasFilters = Object.values(params).some((v) => String(v || "").trim() !== "");
      const data = hasFilters ? await api.searchStudents(params) : await api.listStudents();
      setStudents(data);
    } catch (err) {
      setToast({ type: "error", text: err.message });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStudents();
    api.listProjects(true).then((p) => {
      setProjects(p);
      if (p.length > 0) {
        setInviteForm((f) => ({ ...f, project_id: p[0].id }));
      }
    }).catch(() => {});
  }, []);

  const handleSearch = (e) => {
    e.preventDefault();
    fetchStudents(filters);
  };

  const handleSendInvite = async (e) => {
    e.preventDefault();
    if (!inviteModal || !inviteForm.project_id) return;
    try {
      await api.sendInvitation({
        receiver_id: inviteModal.id,
        project_id: Number(inviteForm.project_id),
        proposed_role: inviteForm.proposed_role,
        message: inviteForm.message,
      });
      setToast({ type: "success", text: `Collaboration request sent to ${inviteModal.name}.` });
      setInviteModal(null);
    } catch (err) {
      setToast({ type: "error", text: err.message });
    }
  };

  return (
    <Layout title="BuilderHub – Student Developer Directory">
      <div className="space-y-6">
        {toast.text && (
          <div
            className={`p-3 rounded-lg text-sm border ${
              toast.type === "success"
                ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-300"
                : "bg-rose-500/10 border-rose-500/30 text-rose-300"
            }`}
          >
            {toast.text}
          </div>
        )}

        {/* Search & Filters */}
        <form onSubmit={handleSearch} className="card-surface p-4 grid grid-cols-1 md:grid-cols-4 gap-3">
          <div className="relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
            <input
              className="input-dark pl-9"
              placeholder="Search name, bio, interests..."
              value={filters.q}
              onChange={(e) => setFilters({ ...filters, q: e.target.value })}
            />
          </div>
          <input
            className="input-dark"
            placeholder="Filter by skill (e.g. React, Python)"
            value={filters.skill}
            onChange={(e) => setFilters({ ...filters, skill: e.target.value })}
          />
          <select
            className="input-dark"
            value={filters.role}
            onChange={(e) => setFilters({ ...filters, role: e.target.value })}
          >
            <option value="">All Preferred Roles</option>
            <option value="Machine Learning">Machine Learning Developer</option>
            <option value="Frontend">Frontend Developer</option>
            <option value="Backend">Backend Developer</option>
            <option value="Database">Database Developer</option>
            <option value="UI/UX">UI/UX Designer</option>
            <option value="Data Analyst">Data Analyst</option>
            <option value="Mobile">Mobile App Developer</option>
            <option value="Cloud">Cloud & DevOps Engineer</option>
          </select>
          <div className="flex gap-2">
            <button type="submit" className="btn-primary flex-1">Search</button>
            <button
              type="button"
              onClick={() => {
                const empty = { q: "", skill: "", role: "" };
                setFilters(empty);
                fetchStudents(empty);
              }}
              className="btn-secondary"
            >
              Reset
            </button>
          </div>
        </form>

        {/* Disclaimer */}
        <div className="flex items-center justify-between text-xs text-slate-400">
          <span className="inline-flex items-center gap-1.5">
            <Users className="w-4 h-4 text-blue-400" />
            Showing {students.length} builder(s). Profiles marked "Demo Profile" are synthetic demonstration data.
          </span>
          <span>Skills are self-declared by students.</span>
        </div>

        {/* Grid */}
        {loading ? (
          <div className="text-sm text-slate-400 animate-pulse">Loading builders...</div>
        ) : students.length === 0 ? (
          <div className="card-surface p-8 text-center text-sm text-slate-400">
            No student builders match your current filter criteria.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {students.map((stu) => (
              <StudentCard
                key={stu.id}
                student={stu}
                isSelf={stu.id === user?.id}
                onInvite={(s) => {
                  setInviteForm({
                    project_id: projects[0]?.id || "",
                    proposed_role: s.preferred_roles?.[0] || "Collaborator",
                    message: `Hi ${s.name.split(" ")[0]}, would you like to collaborate on our project?`,
                  });
                  setInviteModal(s);
                }}
              />
            ))}
          </div>
        )}

        {/* Invitation Modal */}
        {inviteModal && (
          <div className="fixed inset-0 z-50 bg-black/70 flex items-center justify-center p-4">
            <div className="card-surface w-full max-w-md p-6">
              <h3 className="text-lg font-bold text-white">Invite {inviteModal.name}</h3>
              <p className="text-xs text-slate-400 mt-1">Send a collaboration request for one of your projects.</p>

              {projects.length === 0 ? (
                <div className="mt-4 text-sm text-amber-300">
                  Create a project in AI Project Scoper or My Projects before sending an invitation.
                </div>
              ) : (
                <form onSubmit={handleSendInvite} className="mt-4 space-y-3.5">
                  <div>
                    <label className="block text-xs text-slate-400 mb-1">Select Project</label>
                    <select
                      className="input-dark"
                      value={inviteForm.project_id}
                      onChange={(e) => setInviteForm({ ...inviteForm, project_id: e.target.value })}
                    >
                      {projects.map((p) => (
                        <option key={p.id} value={p.id}>{p.title}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs text-slate-400 mb-1">Proposed Role</label>
                    <input
                      className="input-dark"
                      required
                      value={inviteForm.proposed_role}
                      onChange={(e) => setInviteForm({ ...inviteForm, proposed_role: e.target.value })}
                    />
                  </div>
                  <div>
                    <label className="block text-xs text-slate-400 mb-1">Message</label>
                    <textarea
                      rows={3}
                      className="input-dark"
                      value={inviteForm.message}
                      onChange={(e) => setInviteForm({ ...inviteForm, message: e.target.value })}
                    />
                  </div>
                  <div className="flex justify-end gap-2 pt-2">
                    <button type="button" onClick={() => setInviteModal(null)} className="btn-secondary">
                      Cancel
                    </button>
                    <button type="submit" className="btn-primary">Send Request</button>
                  </div>
                </form>
              )}
              {projects.length === 0 && (
                <div className="mt-4 flex justify-end">
                  <button onClick={() => setInviteModal(null)} className="btn-secondary">Close</button>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
}
