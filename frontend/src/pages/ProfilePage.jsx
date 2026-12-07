import React, { useState } from "react";
import { CheckCircle2, Plus, Trash2 } from "lucide-react";
import Layout from "../components/Layout";
import { useAuth } from "../context/AuthContext";
import { api } from "../api/client";

const ROLE_OPTIONS = [
  "Machine Learning Developer",
  "Frontend Developer",
  "Backend Developer",
  "Database Developer",
  "UI/UX Designer",
  "Data Analyst",
  "Mobile App Developer",
  "Cloud & DevOps Engineer",
  "IoT Systems Engineer",
];

export default function ProfilePage() {
  const { user, refreshUser } = useAuth();
  const [form, setForm] = useState({
    name: user?.name || "",
    college: user?.college || "",
    department: user?.department || "",
    year: user?.year || "3rd Year",
    bio: user?.bio || "",
    github_url: user?.github_url || "",
    portfolio_url: user?.portfolio_url || "",
    availability_hours: user?.availability_hours || 12,
    availability_schedule: user?.availability_schedule || "",
    preferred_roles: user?.preferred_roles || [],
    interestsText: (user?.interests || []).join(", "),
    skills: user?.skills || [],
  });
  const [newSkill, setNewSkill] = useState({ name: "", category: "Backend", proficiency: 3 });
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState({ type: "", text: "" });

  const toggleRole = (role) => {
    setForm((prev) => ({
      ...prev,
      preferred_roles: prev.preferred_roles.includes(role)
        ? prev.preferred_roles.filter((r) => r !== role)
        : [...prev.preferred_roles, role],
    }));
  };

  const addSkill = () => {
    const clean = newSkill.name.trim();
    if (!clean) return;
    if (form.skills.some((s) => s.name.toLowerCase() === clean.toLowerCase())) {
      setMsg({ type: "error", text: "Skill already exists in your profile." });
      return;
    }
    setForm((prev) => ({
      ...prev,
      skills: [...prev.skills, { ...newSkill, name: clean }],
    }));
    setNewSkill({ name: "", category: "Backend", proficiency: 3 });
    setMsg({ type: "", text: "" });
  };

  const removeSkill = (name) => {
    setForm((prev) => ({
      ...prev,
      skills: prev.skills.filter((s) => s.name !== name),
    }));
  };

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setMsg({ type: "", text: "" });
    try {
      const interests = form.interestsText
        .split(",")
        .map((i) => i.trim())
        .filter(Boolean);

      await api.updateMe({
        name: form.name,
        college: form.college,
        department: form.department,
        year: form.year,
        bio: form.bio,
        github_url: form.github_url,
        portfolio_url: form.portfolio_url,
        availability_hours: Number(form.availability_hours),
        availability_schedule: form.availability_schedule,
        preferred_roles: form.preferred_roles,
        interests,
        skills: form.skills,
      });
      await refreshUser();
      setMsg({ type: "success", text: "Profile updated and saved to database." });
    } catch (err) {
      setMsg({ type: "error", text: err.message || "Failed to save profile" });
    } finally {
      setSaving(false);
    }
  };

  return (
    <Layout title="My Builder Profile">
      <form onSubmit={handleSave} className="max-w-4xl space-y-6">
        {msg.text && (
          <div
            className={`p-3.5 rounded-lg border text-sm flex items-center gap-2 ${
              msg.type === "success"
                ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-300"
                : "bg-rose-500/10 border-rose-500/30 text-rose-300"
            }`}
          >
            <CheckCircle2 className="w-4 h-4 shrink-0" />
            {msg.text}
          </div>
        )}

        <div className="card-surface p-6 space-y-4">
          <h2 className="font-semibold text-white">Academic & Identity Details</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs text-slate-400 mb-1">Full Name</label>
              <input
                className="input-dark"
                required
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">College</label>
              <input
                className="input-dark"
                value={form.college}
                onChange={(e) => setForm({ ...form, college: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Department</label>
              <input
                className="input-dark"
                value={form.department}
                onChange={(e) => setForm({ ...form, department: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Academic Year</label>
              <select
                className="input-dark"
                value={form.year}
                onChange={(e) => setForm({ ...form, year: e.target.value })}
              >
                <option>1st Year</option>
                <option>2nd Year</option>
                <option>3rd Year</option>
                <option>4th Year</option>
                <option>Postgraduate</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs text-slate-400 mb-1">Short Introduction</label>
            <textarea
              rows={3}
              className="input-dark"
              value={form.bio}
              onChange={(e) => setForm({ ...form, bio: e.target.value })}
              placeholder="Tell collaborators what you love building..."
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs text-slate-400 mb-1">GitHub Profile URL (https://github.com/username)</label>
              <input
                className="input-dark"
                value={form.github_url}
                onChange={(e) => setForm({ ...form, github_url: e.target.value })}
                placeholder="https://github.com/username"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Portfolio URL</label>
              <input
                className="input-dark"
                value={form.portfolio_url}
                onChange={(e) => setForm({ ...form, portfolio_url: e.target.value })}
                placeholder="https://yourportfolio.com"
              />
            </div>
          </div>
        </div>

        {/* Availability & Interests */}
        <div className="card-surface p-6 space-y-4">
          <h2 className="font-semibold text-white">Availability & Interests</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs text-slate-400 mb-1">Weekly Availability (Hours/Week)</label>
              <input
                type="number"
                min={1}
                max={60}
                className="input-dark"
                value={form.availability_hours}
                onChange={(e) => setForm({ ...form, availability_hours: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">Preferred Schedule</label>
              <input
                className="input-dark"
                value={form.availability_schedule}
                onChange={(e) => setForm({ ...form, availability_schedule: e.target.value })}
                placeholder="e.g. Evenings & Weekends"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs text-slate-400 mb-1">Interests (comma-separated)</label>
            <input
              className="input-dark"
              value={form.interestsText}
              onChange={(e) => setForm({ ...form, interestsText: e.target.value })}
              placeholder="Healthcare AI, Campus Sustainability, EdTech"
            />
          </div>

          <div>
            <label className="block text-xs text-slate-400 mb-2">Preferred Project Roles</label>
            <div className="flex flex-wrap gap-2">
              {ROLE_OPTIONS.map((role) => {
                const selected = form.preferred_roles.includes(role);
                return (
                  <button
                    type="button"
                    key={role}
                    onClick={() => toggleRole(role)}
                    className={`text-xs px-3 py-1.5 rounded-lg border transition ${
                      selected
                        ? "bg-blue-600/20 border-blue-500 text-blue-300"
                        : "bg-slate-900 border-slate-700 text-slate-400 hover:text-slate-200"
                    }`}
                  >
                    {role}
                  </button>
                );
              })}
            </div>
          </div>
        </div>

        {/* Technical Skills */}
        <div className="card-surface p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="font-semibold text-white">Technical Skills (Self-Declared)</h2>
            <span className="text-[11px] text-slate-500">Proficiency 1 (Beginner) – 5 (Advanced)</span>
          </div>

          <div className="flex flex-wrap gap-2">
            {form.skills.map((sk) => (
              <div
                key={sk.name}
                className="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg bg-slate-800 border border-slate-700 text-xs text-slate-200"
              >
                <span>{sk.name}</span>
                <span className="text-blue-400 font-semibold">{sk.proficiency}/5</span>
                <button
                  type="button"
                  onClick={() => removeSkill(sk.name)}
                  className="text-slate-400 hover:text-rose-400"
                  aria-label={`Remove ${sk.name}`}
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-4 gap-3 pt-2">
            <input
              className="input-dark sm:col-span-2"
              placeholder="Skill name (e.g. React, Python, SQL)"
              value={newSkill.name}
              onChange={(e) => setNewSkill({ ...newSkill, name: e.target.value })}
            />
            <select
              className="input-dark"
              value={newSkill.proficiency}
              onChange={(e) => setNewSkill({ ...newSkill, proficiency: Number(e.target.value) })}
            >
              <option value={1}>1 - Beginner</option>
              <option value={2}>2 - Basic</option>
              <option value={3}>3 - Intermediate</option>
              <option value={4}>4 - Proficient</option>
              <option value={5}>5 - Advanced</option>
            </select>
            <button type="button" onClick={addSkill} className="btn-secondary">
              <Plus className="w-4 h-4" />
              Add Skill
            </button>
          </div>
        </div>

        <div className="flex justify-end">
          <button type="submit" disabled={saving} className="btn-primary px-6">
            {saving ? "Saving..." : "Save Profile Changes"}
          </button>
        </div>
      </form>
    </Layout>
  );
}
