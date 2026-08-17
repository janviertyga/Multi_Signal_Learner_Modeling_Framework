import { useEffect, useState } from "react";
import { api, unwrap } from "../api";

export default function AdminSchoolsManager() {
  const [schools, setSchools] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [banner, setBanner] = useState(null);
  const [form, setForm] = useState({ name: "", site_type: "urban", district: "", low_bandwidth_mode: false });

  async function loadAll() {
    setError(null);
    try {
      setSchools(unwrap(await api.schools()));
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadAll();
  }, []);

  async function createSchool(e) {
    e.preventDefault();
    try {
      await api.createSchool(form);
      setBanner(`Created ${form.name}.`);
      setForm({ name: "", site_type: "urban", district: "", low_bandwidth_mode: false });
      loadAll();
    } catch (e) {
      setBanner(`Error: ${e.message}`);
    }
  }

  async function removeSchool(id) {
    if (!confirm("Delete this school? All associated users must be reassigned first.")) return;
    try {
      await api.deleteSchool(id);
      loadAll();
    } catch (e) {
      setBanner(`Error: ${e.message}`);
    }
  }

  if (loading) return <p className="muted">Loading schools…</p>;
  if (error) return <p className="quick-check__result--error">{error}</p>;

  return (
    <div className="grid" style={{ gap: "2rem" }}>
      {banner && <div className="banner">{banner}</div>}

      <section className="card">
        <h2 className="card__title">Add a school</h2>
        <form onSubmit={createSchool} className="form-grid">
          <label>
            Name
            <input required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          </label>
          <label>
            Site type
            <select value={form.site_type} onChange={(e) => setForm({ ...form, site_type: e.target.value })}>
              <option value="urban">Urban / high-connectivity</option>
              <option value="rural">Rural / low-connectivity</option>
            </select>
          </label>
          <label>
            District
            <input value={form.district} onChange={(e) => setForm({ ...form, district: e.target.value })} />
          </label>
          <label className="toolbar__toggle" style={{ marginTop: "1.6rem" }}>
            <input type="checkbox" checked={form.low_bandwidth_mode} onChange={(e) => setForm({ ...form, low_bandwidth_mode: e.target.checked })} />
            Low-bandwidth mode
          </label>
          <button className="btn btn--primary" type="submit">Create school</button>
        </form>
      </section>

      <section className="card">
        <h2 className="card__title">All schools</h2>
        {schools.length === 0 ? (
          <p className="muted">No schools yet.</p>
        ) : (
          <table className="at-risk-table">
            <thead>
              <tr><th>Name</th><th>Type</th><th>District</th><th></th></tr>
            </thead>
            <tbody>
              {schools.map((s) => (
                <tr key={s.id}>
                  <td>{s.name}</td>
                  <td className="muted">{s.site_type}</td>
                  <td className="muted">{s.district || "—"}</td>
                  <td>
                    <button className="btn btn--ghost btn--small" onClick={() => removeSchool(s.id)}>Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </div>
  );
}
