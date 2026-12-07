import React, { lazy, Suspense } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";

import LandingPage from "./pages/LandingPage";
const LoginPage = lazy(() => import("./pages/LoginPage"));
const RegisterPage = lazy(() => import("./pages/RegisterPage"));
const DashboardPage = lazy(() => import("./pages/DashboardPage"));
const ProfilePage = lazy(() => import("./pages/ProfilePage"));
const BuilderHubPage = lazy(() => import("./pages/BuilderHubPage"));
const ProjectScoperPage = lazy(() => import("./pages/ProjectScoperPage"));
const SkillGapPage = lazy(() => import("./pages/SkillGapPage"));
const SmartMatchPage = lazy(() => import("./pages/SmartMatchPage"));
const InvitationsPage = lazy(() => import("./pages/InvitationsPage"));
const MyProjectsPage = lazy(() => import("./pages/MyProjectsPage"));
const WorkspacePage = lazy(() => import("./pages/WorkspacePage"));
const SettingsPage = lazy(() => import("./pages/SettingsPage"));

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Suspense fallback={<div className="min-h-screen grid place-items-center bg-[#0B1120] text-slate-300 text-sm">Loading Skillora…</div>}>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />

          <Route path="/dashboard" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
          <Route path="/profile" element={<ProtectedRoute><ProfilePage /></ProtectedRoute>} />
          <Route path="/builders" element={<ProtectedRoute><BuilderHubPage /></ProtectedRoute>} />
          <Route path="/scoper" element={<ProtectedRoute><ProjectScoperPage /></ProtectedRoute>} />
          <Route path="/skill-gap" element={<ProtectedRoute><SkillGapPage /></ProtectedRoute>} />
          <Route path="/smartmatch" element={<ProtectedRoute><SmartMatchPage /></ProtectedRoute>} />
          <Route path="/invitations" element={<ProtectedRoute><InvitationsPage /></ProtectedRoute>} />
          <Route path="/projects" element={<ProtectedRoute><MyProjectsPage /></ProtectedRoute>} />
          <Route path="/workspace" element={<ProtectedRoute><WorkspacePage /></ProtectedRoute>} />
          <Route path="/workspace/:projectId" element={<ProtectedRoute><WorkspacePage /></ProtectedRoute>} />
          <Route path="/settings" element={<ProtectedRoute><SettingsPage /></ProtectedRoute>} />

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
        </Suspense>
      </BrowserRouter>
    </AuthProvider>
  );
}
