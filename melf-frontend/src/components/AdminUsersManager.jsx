import { useEffect, useState } from "react";
import { api, unwrap } from "../api";

const ROLES = ["student", "teacher", "admin"];

export default function AdminUsersManager({ roleFilter, title }) {
  const [users, setUsers] = useState([]);
  const [schools, setSchools] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [banner, setBanner] = useState(null);
  const [form, setForm] = useState({ username: "", password: "", role: roleFilter || "student", school: "" });

  async function loadAll() {
    setError(null);
    try {
      const [usersData, schoolsData] = await Promise.all([api.adminUsers(), api.schools()]);
      setUsers(unwrap(usersData));
      setSchools(unwrap(schoolsData));
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadAll();
  }, []);

  async function createUser(e) {
    e.preventDefault();
    try {
      await api.adminCreateUser({ ...form, school: form.school ? Number(form.school) : null });
      setBanner(`Created ${form.username}.`);
      setForm({ username: "", password: "", role: roleFilter || "student", school: "" });
      loadAll();
    } catch (e) {
      setBanner(`Error: ${e.message}`);
    }
  }

  async function toggleActive(user) {
    await api.updateUser(user.id, { is_active: !user.is_active });
    loadAll();
  }

  async function changeRole(user, role) {
    await api.updateUser(user.id, { role });
    loadAll();
  }

  async function removeUser(user) {
    if (!confirm(`Delete ${user.username}? This can't be undone.`)) return;
    await api.deleteUser(user.id);
    loadAll();
  }

  if (loading) return <p className="muted">Loading users…</p>;
  if (error) return <p className="quick-check__result--error">{error}</p>;

  const visibleUsers = roleFilter ? users.filter((u) => u.role === roleFilter) : users;

  return (
    <div className="grid" style={{ gap: "2rem" }}>
      {banner && <div className="banner">{banner}</div>}

      <section className="card">
        <h2 className="card__title">{title ? `Create a ${roleFilter}` : "Create a user"}</h2>
        <form onSubmit={createUser} className="form-grid">
          <label>
            Username
            <input required value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} />
          </label>
          <label>
            Password
            <input required type="password" minLength={8} value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
          </label>
          {!roleFilter && (
            <label>
              Role
              <select value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })}>
                {ROLES.map((r) => <option key={r} value={r}>{r}</option>)}
              </select>
            </label>
          )}
          <label>
            School
            <select value={form.school} onChange={(e) => setForm({ ...form, school: e.target.value })}>
              <option value="">— none —</option>
              {schools.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
            </select>
          </label>
          <button className="btn btn--primary" type="submit">Create {roleFilter || "user"}</button>
        </form>
      </section>

      <section className="card">
        <h2 className="card__title">{title || "All users"}</h2>
        <table className="at-risk-table">
          <thead>
            <tr><th>Username</th><th>Role</th><th>School</th><th>Active</th><th></th></tr>
          </thead>
          <tbody>
            {visibleUsers.map((u) => (
              <tr key={u.id}>
                <td>{u.username}</td>
                <td>
                  <select value={u.role} onChange={(e) => changeRole(u, e.target.value)}>
                    {ROLES.map((r) => <option key={r} value={r}>{r}</option>)}
                  </select>
                </td>
                <td className="muted">{u.school_name || "—"}</td>
                <td>
                  <button className={`pill ${u.is_active ? "pill--ok" : "pill--risk"}`} onClick={() => toggleActive(u)}>
                    {u.is_active ? "Active" : "Disabled"}
                  </button>
                </td>
                <td>
                  <button className="btn btn--ghost btn--small" onClick={() => removeUser(u)}>Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  );
}
