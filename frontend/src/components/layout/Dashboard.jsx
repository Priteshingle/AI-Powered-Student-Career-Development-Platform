
import { useState } from "react";

import Sidebar from "./Sidebar";

import ResumeManagement from "../resume/resume_mangement";
import JobRecommendations from "../jobs/JobRecommendations";
import MockInterview from "../interview/MockInterview";
import LearningPlans from "../Learning/LearningPlans";
import Analytics from "../analytics/Analytics";
import MyProfile from "../profile/MyProfile";

function Dashboard({ onLogout }) {
  const [activeSection, setActiveSection] = useState("overview");

  function renderSection() {
    switch (activeSection) {
      case "overview":
        return (
          <div className="dashboard-panel">
            <h2>Dashboard Overview</h2>
            <p>
              Welcome to your Student Career Development Platform.
            </p>

            <div className="feature-grid">
              <div className="feature-card">
                <h3>Resume Management</h3>
                <p>Upload and analyze your resume.</p>
              </div>

              <div className="feature-card">
                <h3>Job Recommendations</h3>
                <p>Discover jobs based on your skills.</p>
              </div>

              <div className="feature-card">
                <h3>Mock Interviews</h3>
                <p>Practice interview questions.</p>
              </div>

              <div className="feature-card">
                <h3>Learning Plans</h3>
                <p>Improve your skills with AI-generated plans.</p>
              </div>
            </div>
          </div>
        );

      case "profile":
        return <MyProfile />;

      case "resumes":
        return <ResumeManagement />;

      case "jobs":
        return <JobRecommendations />;

      case "interviews":
        return <MockInterview />;

      case "learning":
        return <LearningPlans />;

      case "analytics":
        return <Analytics />;

      default:
        return (
          <div className="dashboard-panel">
            <h2>Page not found</h2>
          </div>
        );
    }
  }

  return (
    <div className="dashboard-layout">
      <Sidebar
        activeSection={activeSection}
        onNavigate={setActiveSection}
        onLogout={onLogout}
      />

      <main className="dashboard-main">
        <header className="dashboard-header">
          <h1>Student Career Development</h1>
        </header>

        {renderSection()}
      </main>
    </div>
  );
}

export default Dashboard;
