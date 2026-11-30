
import { useEffect, useState } from "react";
import { apiRequest } from "../../service/api";

function InterviewHistory({ onSelectInterview }) {
  const [interviews, setInterviews] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadHistory() {
      setLoading(true);
      setError("");

      try {
        const data = await apiRequest("/interviews/history");
        setInterviews(data.interviews || []);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }

    loadHistory();
  }, []);

  return (
    <div className="dashboard-panel">
      <h2>Interview History</h2>

      {loading && <p>Loading interview history...</p>}
      {error && <p className="error">{error}</p>}

      {!loading && interviews.length === 0 && !error && (
        <p>No previous interviews found.</p>
      )}

      {interviews.map((interview) => (
        <div className="resume-card" key={interview._id}>
          <h3>{interview.job_role}</h3>

          <p>Difficulty: {interview.difficulty}</p>
          <p>Type: {interview.interview_type}</p>
          <p>Status: {interview.status}</p>
          <p>
            Questions: {interview.questions?.length || 0}
          </p>

          <button onClick={() => onSelectInterview(interview)}>
            View Results
          </button>
        </div>
      ))}
    </div>
  );
}

export default InterviewHistory;
