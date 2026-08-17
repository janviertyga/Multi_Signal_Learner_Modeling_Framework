import { Navigate, Route, BrowserRouter as Router, Routes } from "react-router-dom";
import { AuthProvider, useAuth } from "./AuthContext";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";
import StudentDashboard from "./pages/StudentDashboard";
import TeacherDashboard from "./pages/TeacherDashboard";
import AdminDashboard from "./pages/AdminDashboard";

function RequireAuth({ roles, children }) {
  const { user, loading } = useAuth();
  if (loading) return <div className="full-screen-loading">Loading…</div>;
  if (!user) return <Navigate to="/login" replace />;
  if (roles && !roles.includes(user.role)) {
    return <Navigate to={homeFor(user.role)} replace />;
  }
  return children;
}

function homeFor(role) {
  if (role === "student") return "/";
  if (role === "teacher") return "/teacher";
  return "/admin";
}

function LoginRoute() {
  const { user, loading } = useAuth();
  if (loading) return <div className="full-screen-loading">Loading…</div>;
  if (user) return <Navigate to={homeFor(user.role)} replace />;
  return <LoginPage />;
}

export default function App() {
  return (
    <Router>
      <AuthProvider>
        <Routes>
          <Route path="/login" element={<LoginRoute />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route
            path="/"
            element={
              <RequireAuth roles={["student"]}>
                <StudentDashboard />
              </RequireAuth>
            }
          />
          <Route
            path="/teacher"
            element={
              <RequireAuth roles={["teacher"]}>
                <TeacherDashboard />
              </RequireAuth>
            }
          />
          <Route
            path="/admin"
            element={
              <RequireAuth roles={["admin"]}>
                <AdminDashboard />
              </RequireAuth>
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AuthProvider>
    </Router>
  );
}
