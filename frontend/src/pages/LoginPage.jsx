import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { AlertCircle, Sparkles } from "lucide-react";
import Logo from "../components/Logo";
import { useAuth } from "../context/AuthContext";

export default function LoginPage() {
  const { login, demoLogin } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await login(email, password);
      navigate("/dashboard");
    } catch (err) {
      setError(err.message || "Unable to sign in");
    } finally {
      setLoading(false);
    }
  };

  const handleDemo = async () => {
    setError("");
    setLoading(true);
    try {
      await demoLogin();
      navigate("/dashboard");
    } catch (err) {
      setError(err.message || "Demo login unavailable");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#0B1120] flex flex-col justify-center items-center px-4 py-12">
      <Link to="/" className="mb-8">
        <Logo />
      </Link>

      <div className="card-surface w-full max-w-md p-7">
        <h1 className="text-xl font-bold text-white">Welcome back</h1>
        <p className="text-sm text-slate-400 mt-1">Sign in to your SKILLORA campus builder account.</p>

        {error && (
          <div className="mt-4 p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-5 space-y-4">
          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">Email Address</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="input-dark"
              placeholder="student@campus.edu"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">Password</label>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="input-dark"
              placeholder="••••••••"
            />
          </div>

          <button type="submit" disabled={loading} className="btn-primary w-full">
            {loading ? "Signing in..." : "Sign In"}
          </button>
        </form>

        <div className="mt-5 pt-5 border-t border-slate-800">
          <button
            type="button"
            onClick={handleDemo}
            disabled={loading}
            className="btn-secondary w-full border-violet-500/40 hover:border-violet-400/60 text-violet-200"
          >
            <Sparkles className="w-4 h-4 text-violet-400" />
            Launch Hackathon Demo Account (Synthetic Profile)
          </button>
          <p className="mt-2 text-[11px] text-center text-slate-500">
            Logs in as synthetic demo builder Aarav Mehta to explore all AI workflows immediately.
          </p>
        </div>

        <p className="mt-5 text-center text-xs text-slate-400">
          New to SKILLORA?{" "}
          <Link to="/register" className="text-blue-400 hover:text-blue-300 font-medium">
            Create an account
          </Link>
        </p>
      </div>
    </div>
  );
}
