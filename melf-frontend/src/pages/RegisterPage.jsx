import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../AuthContext";

export default function RegisterPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ username: "", password: "", first_name: "", last_name: "" });
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await api.register(form);
      await login(form.username, form.password);
      navigate("/");
    } catch (err) {
      setError(err.data?.username?.[0] || err.data?.password?.[0] || "Couldn't create that account.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="login">
      <section className="login__hero">
        <p className="login__eyebrow">Student sign-up</p>
        <h1 className="login__headline">
          Start your own
          <br />
          mastery profile.
        </h1>
        <p className="login__lede">
          Registering creates a student account only. Teacher and administrator
          accounts are provisioned by your school's administrator.
        </p>
      </section>

      <section className="login__panel">
        <div className="login__card">
          <h2>Create your account</h2>
          <p className="muted">It only takes a minute.</p>

          <form onSubmit={handleSubmit} className="login__form">
            <label>
              Username
              <input required value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} autoFocus />
            </label>
            <label>
              Password
              <input required type="password" minLength={8} value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
            </label>
            <label>
              First name
              <input value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} />
            </label>
            <label>
              Last name
              <input value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} />
            </label>

            {error && <p className="login__error">{error}</p>}

            <button className="btn btn--primary btn--full" type="submit" disabled={busy}>
              {busy ? "Creating account…" : "Create account"}
            </button>
          </form>

          <div className="login__demo">
            <p>Already have an account? <Link to="/login">Sign in</Link></p>
          </div>
        </div>
      </section>
    </div>
  );
}
