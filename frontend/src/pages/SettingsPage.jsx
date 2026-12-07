import React from "react";
import { ShieldCheck } from "lucide-react";
import Layout from "../components/Layout";
import { useAuth } from "../context/AuthContext";

export default function SettingsPage() {
  const { user, logout } = useAuth();

  return (
    <Layout title="Account & Privacy Settings">
      <div className="max-w-2xl space-y-6">
        <div className="card-surface p-6 space-y-3">
          <h2 className="font-semibold text-white flex items-center gap-2">
            <ShieldCheck className="w-5 h-5 text-blue-400" />
            Account Summary
          </h2>
          <div className="text-sm text-slate-300 space-y-1">
            <p><span className="text-slate-400">Name:</span> {user?.name}</p>
            <p><span className="text-slate-400">Private Email:</span> {user?.email} (hidden from public BuilderHub)</p>
            <p><span className="text-slate-400">Account Type:</span> {user?.is_demo ? "Synthetic Demo Profile" : "Registered Student Account"}</p>
          </div>
        </div>

        <div className="card-surface p-6 space-y-3">
          <h3 className="font-semibold text-white">Responsible AI & Data Transparency</h3>
          <ul className="text-xs text-slate-400 space-y-1.5 list-disc list-inside">
            <li>Self-declared technical skills are displayed honestly without claiming external verification.</li>
            <li>SmartMatch recommendations expose exact 4-factor score breakdowns and do not guarantee team success.</li>
            <li>Synthetic demonstration profiles are clearly labelled throughout BuilderHub, SmartMatch, and the Dashboard.</li>
          </ul>
        </div>

        <button onClick={logout} className="btn-secondary text-rose-300 border-rose-500/30">
          Sign Out of Session
        </button>
      </div>
    </Layout>
  );
}