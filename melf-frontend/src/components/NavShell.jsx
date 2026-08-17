import { useAuth } from "../AuthContext";

export default function NavShell({ children, tabs, activeTab, onTabChange, title }) {
  const { user, logout } = useAuth();

  return (
    <div className="shell">
      <aside className="shell__nav">
        <div className="shell__brand">
          <span className="shell__brand-mark">MELF</span>
          <span className="shell__brand-sub">{title || "Adaptive Learning · Rwanda"}</span>
        </div>

        {tabs && (
          <nav className="shell__links">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                className={`shell__link ${activeTab === tab.id ? "shell__link--active" : ""}`}
                onClick={() => onTabChange(tab.id)}
              >
                {tab.label}
              </button>
            ))}
          </nav>
        )}

        <div className="shell__user">
          <div className="shell__user-name">{user?.first_name || user?.username}</div>
          <div className="shell__user-role">{user?.role}</div>
          <button className="btn btn--ghost btn--small" onClick={logout}>
            Sign out
          </button>
        </div>
      </aside>
      <main className="shell__main">{children}</main>
    </div>
  );
}
