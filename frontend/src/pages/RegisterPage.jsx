import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { AlertCircle, Sparkles } from "lucide-react";
import Logo from "../components/Logo";
import { useAuth } from "../context/AuthContext";

export default function RegisterPage() {
  const { register, demoLogin } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    college: "National Institute of Campus Engineering",
    department: "Computer Science",
    year: "3rd Year",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [demoLoading, setDemoLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    if (form.password.length < 8) {
      setError("Password must be at least 8 characters long.");
      return;
    }
    setLoading(true);
    try {
      await register(form);
      navigate("/profile");
    } catch (err) {
      setError(err.message || "Registration failed");
    } finally {
      setLoading(false);
    }
  };

  const handleDemoLogin = async () => {
    setError("");
    setDemoLoading(true);
    try {
      await demoLogin();
      navigate("/dashboard");
    } catch (err) {
      setError(err.message || "Could not launch the demo account.");
    } finally {
      setDemoLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#0B1120] flex flex-col justify-center items-center px-4 py-12">
      <Link to="/" className="mb-8">
        <Logo />
      </Link>

      <div className="card-surface w-full max-w-md p-7">
        <h1 className="text-xl font-bold text-white">Create Builder Account</h1>
        <p className="text-sm text-slate-400 mt-1">Join the campus collaboration network.</p>

        {error && (
          <div className="mt-4 p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-5 space-y-3.5">
          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1">Full Name</label>
            <input
              type="text"
              required
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              className="input-dark"
              placeholder="e.g. Riya Sharma"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1">College email</label>
            <input
              type="email"
              required
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              className="input-dark"
              placeholder="riya@yourcollege.edu"
            />
            <p className="mt-1 text-[11px] text-slate-500">Use your campus address. Email ownership verification is not enabled in this prototype yet.</p>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1">Password (min 8 chars)</label>
            <input
              type="password"
              required
              minLength={8}
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              className="input-dark"
              placeholder="••••••••"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1">College Name</label>
            <input
              type="text"
              required
              value={form.college}
              onChange={(e) => setForm({ ...form, college: e.target.value })}
              className="input-dark"
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">Department</label>
              <input
                type="text"
                required
                value={form.department}
                onChange={(e) => setForm({ ...form, department: e.target.value })}
                className="input-dark"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">Academic Year</label>
              <select
                value={form.year}
                onChange={(e) => setForm({ ...form, year: e.target.value })}
                className="input-dark"
              >
                <option>1st Year</option>
                <option>2nd Year</option>
                <option>3rd Year</option>
                <option>4th Year</option>
                <option>Postgraduate</option>
              </select>
            </div>
          </div>

          <button type="submit" disabled={loading} className="btn-primary w-full mt-2">
            {loading ? "Creating account..." : "Create Account"}
          </button>
        </form>

        <div className="relative mt-5 rounded-xl border border-violet-400/60 bg-gradient-to-r from-violet-500/15 via-blue-500/10 to-violet-500/15 p-3.5 shadow-[0_0_24px_rgba(139,92,246,0.14)]">
          <span className="absolute -top-2.5 left-3 rounded-full border border-violet-300/40 bg-[#111827] px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider text-violet-200">
            Try Skillora now
          </span>
          <button
            type="button"
            onClick={handleDemoLogin}
            disabled={demoLoading}
            className="flex w-full items-center justify-center gap-2 rounded-lg bg-gradient-to-r from-blue-600 to-violet-600 px-4 py-3 text-sm font-semibold text-white shadow-lg shadow-violet-950/30 transition hover:from-blue-500 hover:to-violet-500 disabled:cursor-wait disabled:opacity-70"
          >
            <Sparkles className="h-4 w-4" />
            {demoLoading ? "Opening demo account..." : "Explore with the demo account"}
          </button>
          <p className="mt-2 text-center text-[11px] text-slate-300">Skip signup and explore the app with a sample builder profile.</p>
        </div>

        <p className="mt-5 text-center text-xs text-slate-400">
          Already registered?{" "}
          <Link to="/login" className="text-blue-400 hover:text-blue-300 font-medium">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
}
