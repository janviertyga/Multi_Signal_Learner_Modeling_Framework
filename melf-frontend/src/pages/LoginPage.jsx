import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../AuthContext";

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const user = await login(username, password);
      const dest = user.role === "student" ? "/" : user.role === "teacher" ? "/teacher" : "/admin";
      navigate(dest);
    } catch {
      setError("That username or password wasn't recognized.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="login">
      <section className="login__hero">
        <p className="login__eyebrow">Multi-signal learner modeling</p>
        <h1 className="login__headline">
          Every recommendation
          <br />
          shows its working.
        </h1>
        <p className="login__lede">
          MELF tracks accuracy, pace, and engagement per skill using transparent Bayesian
          Knowledge Tracing — then explains, in plain language, exactly why each lesson was
          suggested next.
        </p>
        <div className="login__figures">
          <div>
            <span className="login__figure-value">5</span>
            <span className="login__figure-label">skill domains tracked</span>
          </div>
          <div>
            <span className="login__figure-value">0</span>
            <span className="login__figure-label">black-box recommendations</span>
          </div>
        </div>
      </section>

      <section className="login__panel">
        <div className="login__card">
          <h2>Sign in</h2>
          <p className="muted">Use a demo account, or your MELF credentials.</p>

          <form onSubmit={handleSubmit} className="login__form">
            <label>
              Username
              <input value={username} onChange={(e) => setUsername(e.target.value)} autoFocus />
            </label>
            <label>
              Password
              <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
            </label>

            {error && <p className="login__error">{error}</p>}

            <button className="btn btn--primary btn--full" type="submit" disabled={busy}>
              {busy ? "Signing in…" : "Sign in"}
            </button>
          </form>

          <div className="login__demo">
            <p>Demo accounts (password: DemoPass123!)</p>
            <ul>
              <li>student_demo1 / student_demo2 — student</li>
              <li>teacher_demo — teacher</li>
            </ul>
            <p style={{ marginTop: "1rem" }}>
              New student? <Link to="/register">Create an account</Link>
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
