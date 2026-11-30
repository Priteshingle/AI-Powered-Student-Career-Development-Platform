
import { useEffect, useState } from "react";
import { apiRequest } from "../../service/api";

function Analytics() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadAnalytics() {
    try {
      setLoading(true);
      setError("");

      const data = await apiRequest("/analytics/dashboard");

      setAnalytics(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadAnalytics();
  }, []);

  if (loading) {
    return (
      <div className="dashboard-panel">
        <p>Loading analytics...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="dashboard-panel">
        <p className="error-message">{error}</p>
        <button onClick={loadAnalytics}>Try Again</button>
      </div>
    );
  }

  if (!analytics) {
    return <p>No analytics available.</p>;
  }

  const resume = analytics.resume_statistics;
  const jobs = analytics.job_statistics;
  const interviews = analytics.interview_statistics;

  const statistics = [
    {
      title: "Resumes Uploaded",
      value: resume.total_uploaded,
      description: "Total resumes uploaded",
    },
    {
      title: "Resumes Analyzed",
      value: resume.total_analyzed,
      description: "AI analyzed resumes",
    },
    {
      title: "Job Recommendations",
      value: jobs.total_recommendations,
      description: "Recommendations generated",
    },
    {
      title: "Total Interviews",
      value: interviews.total_interviews,
      description: "Interview sessions created",
    },
    {
      title: "Completed Interviews",
      value: interviews.completed_interviews,
      description: "Completed interview sessions",
    },
    {
      title: "Total Answers",
      value: interviews.total_answers,
      description: "Interview answers submitted",
    },
    {
      title: "Average Interview Score",
      value: `${interviews.average_score}/10`,
      description: "Average AI evaluation score",
    },
  ];

  return (
    <div className="dashboard-panel">
      <div className="analytics-header">
        <div>
          <h2>Career Analytics</h2>
          <p>Track your career development progress.</p>
        </div>

        <button onClick={loadAnalytics}>
          Refresh Analytics
        </button>
      </div>

      <div className="analytics-grid">
        {statistics.map((item) => (
          <div className="analytics-card" key={item.title}>
            <h3>{item.title}</h3>

            <h2>{item.value}</h2>

            <p>{item.description}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

export default Analytics;
