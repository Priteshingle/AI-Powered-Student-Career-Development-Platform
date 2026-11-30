
import { useEffect, useState } from "react";
import { apiRequest } from "../../service/api";

function ResumeManagement() {
  const [resumes, setResumes] = useState([]);
  const [selectedFile, setSelectedFile] = useState(null);

  const [loading, setLoading] = useState(false);
  const [loadingResumes, setLoadingResumes] = useState(false);

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const [analysis, setAnalysis] = useState(null);
  const [analyzingId, setAnalyzingId] = useState(null);

  async function loadResumes() {
    setLoadingResumes(true);
    setError("");

    try {
      const data = await apiRequest("/resume/");
      setResumes(data.resumes || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoadingResumes(false);
    }
  }

  useEffect(() => {
    loadResumes();
  }, []);

  async function handleUpload(e) {
    e.preventDefault();

    if (!selectedFile) {
      setError("Please select a PDF file.");
      return;
    }

    setLoading(true);
    setError("");
    setMessage("");

    const formData = new FormData();
    formData.append("file", selectedFile);

    try {
      const data = await apiRequest("/resume/uploads", {
        method: "POST",
        body: formData,
      });

      setMessage(data.message || "Resume uploaded successfully.");
      setSelectedFile(null);
      e.target.reset();

      await loadResumes();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleDownload(resumeId, filename) {
    setError("");
    setMessage("");

    try {
      const token = localStorage.getItem("access_token");

      const response = await fetch(
        `http://127.0.0.1:8000/resume/${resumeId}/download`,
        {
          method: "GET",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      if (!response.ok) {
        throw new Error("Unable to download resume.");
      }

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);

      const link = document.createElement("a");
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();

      link.remove();
      window.URL.revokeObjectURL(url);

      setMessage("Resume downloaded successfully.");
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleDelete(resumeId) {
    const confirmed = window.confirm(
      "Are you sure you want to delete this resume?"
    );

    if (!confirmed) return;

    setError("");
    setMessage("");

    try {
      const data = await apiRequest(`/resume/${resumeId}`, {
        method: "DELETE",
      });

      setMessage(data.message || "Resume deleted successfully.");

      if (analysis?.resume_id === resumeId) {
        setAnalysis(null);
      }

      await loadResumes();
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleAnalyze(resumeId) {
    setAnalyzingId(resumeId);
    setError("");
    setMessage("");
    setAnalysis(null);

    try {
      const data = await apiRequest(
        `/resume/${resumeId}/analyze`,
        { method: "POST" }
      );

      setAnalysis({
        ...data.analysis,
        resume_id: resumeId,
      });

      setMessage(data.msg || "Resume analyzed successfully.");
    } catch (err) {
      setError(err.message);
    } finally {
      setAnalyzingId(null);
    }
  }

  return (
    <div className="dashboard-panel">
      <h2>Resume Management</h2>

      <p>Upload your resume and manage your saved resumes.</p>

      <form onSubmit={handleUpload} className="resume-upload">
        <input
          type="file"
          accept=".pdf,application/pdf"
          onChange={(e) => setSelectedFile(e.target.files[0])}
        />

        <button type="submit" disabled={loading}>
          {loading ? "Uploading..." : "Upload Resume"}
        </button>
      </form>

      {message && <p className="success">{message}</p>}
      {error && <p className="error">{error}</p>}

      <div className="resume-list">
        <h3>Your Resumes</h3>

        {loadingResumes ? (
          <p>Loading resumes...</p>
        ) : resumes.length === 0 ? (
          <p>No resumes uploaded yet.</p>
        ) : (
          resumes.map((resume) => (
            <div className="resume-card" key={resume._id}>
              <h4>{resume.filename}</h4>

              <p>Resume ID: {resume._id}</p>
              <p>Type: {resume.content_type}</p>

              <button
                onClick={() =>
                  handleDownload(resume._id, resume.filename)
                }
              >
                Download Resume
              </button>

              <button onClick={() => handleDelete(resume._id)}>
                Delete Resume
              </button>

              <button
                onClick={() => handleAnalyze(resume._id)}
                disabled={analyzingId === resume._id}
              >
                {analyzingId === resume._id
                  ? "Analyzing..."
                  : "Analyze Resume"}
              </button>
            </div>
          ))
        )}
      </div>

      {/* AI Resume Analysis */}
      {analysis && (
        <div className="resume-analysis">
          <h3>AI Resume Analysis</h3>

          {Object.entries(analysis)
            .filter(([key]) => key !== "resume_id")
            .map(([key, value]) => (
              <div className="analysis-item" key={key}>
                <h4>{key.replace(/_/g, " ").toUpperCase()}</h4>

                {Array.isArray(value) ? (
                  <ul>
                    {value.map((item, index) => (
                      <li key={index}>
                        {typeof item === "object" && item !== null
                          ? JSON.stringify(item)
                          : String(item)}
                      </li>
                    ))}
                  </ul>
                ) : typeof value === "object" && value !== null ? (
                  <pre>{JSON.stringify(value, null, 2)}</pre>
                ) : (
                  <p>{String(value)}</p>
                )}
              </div>
            ))}
        </div>
      )}
    </div>
  );
}

export default ResumeManagement;
