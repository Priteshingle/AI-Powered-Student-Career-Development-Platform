
import { useEffect, useState } from "react";
import { apiRequest } from "../../service/api";

function CreateInterview({ onInterviewCreated }) {
  const [resumes, setResumes] = useState([]);

  const [resumeId, setResumeId] = useState("");
  const [jobRole, setJobRole] = useState("");
  const [difficulty, setDifficulty] = useState("Medium");
const [interviewType, setInterviewType] = useState("Technical");

  const [loading, setLoading] = useState(false);
  const [loadingResumes, setLoadingResumes] = useState(false);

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

  async function handleSubmit(e) {
    e.preventDefault();

    if (!resumeId) {
      setError("Please select an analyzed resume.");
      return;
    }

    if (!jobRole.trim()) {
      setError("Please enter a job role.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const data = await apiRequest(
        `/interviews/create/${resumeId}`,
        {
          method: "POST",
          body: JSON.stringify({
            job_role: jobRole,
            difficulty: difficulty,
            interview_type: interviewType,
          }),
        }
      );

      onInterviewCreated(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="dashboard-panel">
      <h2>Create Mock Interview</h2>

      <p>
        Generate AI interview questions based on your resume and career goal.
      </p>

      <form onSubmit={handleSubmit} className="interview-form">

        <label>Select Analyzed Resume</label>

        <select
          value={resumeId}
          onChange={(e) => setResumeId(e.target.value)}
          required
        >
          <option value="">Select Resume</option>

          {resumes.map((resume) => (
            <option key={resume._id} value={resume._id}>
              {resume.filename}
            </option>
          ))}
        </select>

        {loadingResumes && <p>Loading resumes...</p>}

        <label>Job Role</label>

        <input
          type="text"
          placeholder="Example: Python Developer"
          value={jobRole}
          onChange={(e) => setJobRole(e.target.value)}
          required
        />

        <label>Difficulty</label>

        <select
          value={difficulty}
          onChange={(e) => setDifficulty(e.target.value)}
        >
          <option value="easy">Easy</option>
          <option value="medium">Medium</option>
          <option value="hard">Hard</option>
        </select>

        <label>Interview Type</label>

        <select
          value={interviewType}
          onChange={(e) => setInterviewType(e.target.value)}
        >
          <option value="technical">Technical</option>
          <option value="behavioral">HR</option>
          
        </select>

        {error && <p className="error">{error}</p>}

        <button type="submit" disabled={loading}>
          {loading ? "Generating Questions..." : "Create Interview"}
        </button>

      </form>
    </div>
  );
}

export default CreateInterview;
