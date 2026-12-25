import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";

import { DashboardPage } from "./features/dashboard/DashboardPage";
import { RendererDevPage } from "./features/dev/RendererDevPage";
import { LandingPage } from "./features/landing/LandingPage";
import { LoginPage } from "./features/login/LoginPage";
import { ProblemsPage } from "./features/problems/ProblemsPage";
import { ProfilePage } from "./features/profile/ProfilePage";
import { QuestionPage } from "./features/question/QuestionPage";
import { RegisterPage } from "./features/register/RegisterPage";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/problems" element={<ProblemsPage />} />
        <Route path="/problems/:questionId" element={<QuestionPage />} />
        <Route path="/questions" element={<ProblemsPage />} />
        <Route path="/questions/:questionId" element={<QuestionPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/profile" element={<ProfilePage />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        {import.meta.env.DEV ? (
          <Route path="/dev/renderer" element={<RendererDevPage />} />
        ) : null}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
