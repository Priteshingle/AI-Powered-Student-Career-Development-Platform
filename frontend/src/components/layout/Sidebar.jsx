
function Sidebar({ activeSection, onNavigate, onLogout }) {
  const menuItems = [
    { id: "overview", label: "Dashboard" },
    { id: "profile", label: "My Profile" },
    { id: "resumes", label: "Resume Management" },
    { id: "jobs", label: "Job Recommendations" },
    { id: "interviews", label: "Mock Interviews" },
    { id: "learning", label: "Learning Plans" },
    { id: "analytics", label: "Analytics" },
  ];

  return (
    <aside className="sidebar">
      <h2 className="sidebar-logo">Career Platform</h2>

      <nav className="sidebar-nav">
        {menuItems.map((item) => (
          <button
            key={item.id}
            className={
              activeSection === item.id
                ? "nav-item active"
                : "nav-item"
            }
            onClick={() => onNavigate(item.id)}
          >
            {item.label}
          </button>
        ))}
      </nav>

      <button className="logout-button" onClick={onLogout}>
        Logout
      </button>
    </aside>
  );
}

export default Sidebar;
