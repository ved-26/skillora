import React, { useEffect, useState } from "react";
import { Check, Mail, X } from "lucide-react";
import Layout from "../components/Layout";
import StatusBadge from "../components/StatusBadge";
import { api } from "../api/client";

export default function InvitationsPage() {
  const [received, setReceived] = useState([]);
  const [sent, setSent] = useState([]);
  const [loading, setLoading] = useState(true);
  const [notice, setNotice] = useState("");

  const loadAll = async () => {
    setLoading(true);
    try {
      const [rec, snt] = await Promise.all([api.receivedInvitations(), api.sentInvitations()]);
      setReceived(rec);
      setSent(snt);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleAccept = async (id) => {
    try {
      await api.acceptInvitation(id);
      setNotice("Invitation accepted! You have been added to the project workspace.");
      loadAll();
    } catch (err) {
      setNotice(err.message);
    }
  };

  const handleReject = async (id) => {
    try {
      await api.rejectInvitation(id);
      setNotice("Invitation declined.");
      loadAll();
    } catch (err) {
      setNotice(err.message);
    }
  };

  const handleCancel = async (id) => {
    try {
      await api.cancelInvitation(id);
      setNotice("Pending invitation cancelled.");
      loadAll();
    } catch (err) {
      setNotice(err.message);
    }
  };

  return (
    <Layout title="Collaboration Invitations">
      <div className="space-y-6">
        {notice && (
          <div className="p-3 rounded-lg bg-blue-500/10 border border-blue-500/30 text-blue-200 text-sm">
            {notice}
          </div>
        )}

        {loading ? (
          <div className="text-sm text-slate-400 animate-pulse">Loading invitations...</div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Received */}
            <div className="card-surface p-5 space-y-4">
              <h2 className="font-semibold text-white flex items-center gap-2">
                <Mail className="w-4 h-4 text-blue-400" />
                Received Requests ({received.length})
              </h2>
              {received.length === 0 ? (
                <p className="text-sm text-slate-400">No collaboration requests received yet.</p>
              ) : (
                <div className="space-y-3">
                  {received.map((inv) => (
                    <div key={inv.id} className="p-4 rounded-lg bg-[#0B1120] border border-slate-800 space-y-2">
                      <div className="flex items-start justify-between gap-2">
                        <div>
                          <p className="text-sm font-semibold text-white">{inv.project_title}</p>
                          <p className="text-xs text-slate-400">
                            From {inv.sender_name} • Role: <span className="text-blue-300">{inv.proposed_role}</span>
                          </p>
                        </div>
                        <StatusBadge label={inv.status} />
                      </div>
                      {inv.message && <p className="text-xs text-slate-300">{inv.message}</p>}
                      {inv.status === "pending" && (
                        <div className="flex gap-2 pt-2">
                          <button
                            onClick={() => handleAccept(inv.id)}
                            className="text-xs px-3 py-1.5 rounded-lg bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300 border border-emerald-500/30 inline-flex items-center gap-1"
                          >
                            <Check className="w-3.5 h-3.5" /> Accept
                          </button>
                          <button
                            onClick={() => handleReject(inv.id)}
                            className="text-xs px-3 py-1.5 rounded-lg bg-rose-600/20 hover:bg-rose-600/30 text-rose-300 border border-rose-500/30 inline-flex items-center gap-1"
                          >
                            <X className="w-3.5 h-3.5" /> Decline
                          </button>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Sent */}
            <div className="card-surface p-5 space-y-4">
              <h2 className="font-semibold text-white">Sent Requests ({sent.length})</h2>
              {sent.length === 0 ? (
                <p className="text-sm text-slate-400">You haven't sent any collaboration requests yet.</p>
              ) : (
                <div className="space-y-3">
                  {sent.map((inv) => (
                    <div key={inv.id} className="p-4 rounded-lg bg-[#0B1120] border border-slate-800 space-y-2">
                      <div className="flex items-start justify-between gap-2">
                        <div>
                          <p className="text-sm font-semibold text-white">To {inv.receiver_name}</p>
                          <p className="text-xs text-slate-400">
                            {inv.project_title} • Role: {inv.proposed_role}
                          </p>
                        </div>
                        <StatusBadge label={inv.status} />
                      </div>
                      {inv.status === "pending" && (
                        <button
                          onClick={() => handleCancel(inv.id)}
                          className="text-xs text-slate-400 hover:text-rose-300 underline"
                        >
                          Cancel pending request
                        </button>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
}