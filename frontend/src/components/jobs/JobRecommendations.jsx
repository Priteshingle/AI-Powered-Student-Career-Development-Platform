
import { useEffect, useState } from "react";
import { apiRequest } from "../../service/api";

function JobRecommendations() {
  const [resumes, setResumes] = useState([]);
  const [resumeId, setResumeId] = useState("");
  const [jobs, setJobs] = useState([]);

  const [loadingResumes, setLoadingResumes] = useState(false);
  const [loadingJobs, setLoadingJobs] = useState(false);

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadResumes() {
      setLoadingResumes(true);

      try {
        const data = await apiRequest("/resume/");
        setResumes(data.resumes || []);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoadingResumes(false);
      }
    }

    loadResumes();
  }, []);

  async function handleGetRecommendations() {
    if (!resumeId) {
      setError("Please select a resume.");
      return;
    }

    setLoadingJobs(true);
    setError("");
    setMessage("");
    setJobs([]);

    try {
      const data = await apiRequest(
        `/jobs/recommend/${resumeId}`,
        { method: "POST" }
      );

      setJobs(data.recommendations || []);
      setMessage(data.message || "Recommendations generated.");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoadingJobs(false);
    }
  }

  return (
    <div className="dashboard-panel">
      <h2>AI Job Recommendations</h2>

      <p>
        Find job opportunities based on skills extracted from your resume.
      </p>

      <div className="job-selection">
        <select
          value={resumeId}
          onChange={(e) => setResumeId(e.target.value)}
        >
          <option value="">Select a resume</option>

          {resumes.map((resume) => (
            <option key={resume._id} value={resume._id}>
              {resume.filename}
            </option>
          ))}
        </select>

        <button
          onClick={handleGetRecommendations}
          disabled={loadingJobs || !resumeId}
        >
          {loadingJobs ? "Finding Jobs..." : "Find Jobs"}
        </button>
      </div>

      {loadingResumes && <p>Loading resumes...</p>}
      {message && <p className="success">{message}</p>}
      {error && <p className="error">{error}</p>}

      <div className="job-list">
        {jobs.map((job, index) => (
          <div className="job-card" key={job.job_id || index}>
            {typeof job === "object" && job !== null ? (
              Object.entries(job).map(([key, value]) => (
                <div key={key} className="job-detail">
                  <strong>
                    {key.replace(/_/g, " ").toUpperCase()}:
                  </strong>

                  <span>
                    {typeof value === "object" && value !== null
                      ? JSON.stringify(value)
                      : String(value ?? "")}
                  </span>
                </div>
              ))
            ) : (
              <p>{String(job)}</p>
            )}
          </div>
        ))}

        {!loadingJobs && jobs.length === 0 && !error && (
          <p>No recommendations to display yet.</p>
        )}
      </div>
    </div>
  );
}

export default JobRecommendations;
