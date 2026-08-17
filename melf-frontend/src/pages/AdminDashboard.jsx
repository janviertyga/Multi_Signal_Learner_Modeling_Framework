import { useState } from "react";
import AdminSchoolsManager from "../components/AdminSchoolsManager";
import AdminStatsPanel from "../components/AdminStatsPanel";
import AdminUsersManager from "../components/AdminUsersManager";
import ContentManager from "../components/ContentManager";
import NavShell from "../components/NavShell";
import TeacherActivityLog from "../components/TeacherActivityLog";

const TABS = [
  { id: "stats", label: "Overview" },
  { id: "students", label: "Manage students" },
  { id: "teachers", label: "Manage teachers" },
  { id: "schools", label: "Schools" },
  { id: "content", label: "Content" },
  { id: "activity", label: "System activity" },
];

const TAB_COPY = {
  stats: { eyebrow: "System overview", title: "Learner statistics" },
  students: { eyebrow: "User management", title: "Manage students" },
  teachers: { eyebrow: "User management", title: "Manage teachers" },
  schools: { eyebrow: "Deployment sites", title: "Manage schools" },
  content: { eyebrow: "Content library", title: "Manage courses & content" },
  activity: { eyebrow: "System monitoring", title: "Platform activity" },
};

export default function AdminDashboard() {
  const [tab, setTab] = useState("stats");
  const copy = TAB_COPY[tab];

  return (
    <NavShell title="Administrator Portal" tabs={TABS} activeTab={tab} onTabChange={setTab}>
      <header className="page-header">
        <div>
          <p className="page-header__eyebrow">{copy.eyebrow}</p>
          <h1>{copy.title}</h1>
        </div>
      </header>

      {tab === "stats" && <AdminStatsPanel />}
      {tab === "students" && <AdminUsersManager roleFilter="student" title="Students" />}
      {tab === "teachers" && <AdminUsersManager roleFilter="teacher" title="Teachers" />}
      {tab === "schools" && <AdminSchoolsManager />}
      {tab === "content" && <ContentManager />}
      {tab === "activity" && <TeacherActivityLog />}
    </NavShell>
  );
}
