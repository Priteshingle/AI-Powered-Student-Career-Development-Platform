import { useEffect, useState } from "react";
import { apiRequest } from "../../service/api";

function LearningPlans() {
  const [resumes, setResumes] = useState([]);
  const [selectedResume, setSelectedResume] = useState("");
  const [plans, setPlans] = useState([]);

  const [loading, setLoading] = useState(false);
  const [loadingPlans, setLoadingPlans] = useState(true);

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  // Load resumes
  useEffect(() => {
    async function loadResumes() {
      try {
        const data = await apiRequest("/resume/");

        // API returns an object containing the resumes array
        setResumes(data.resumes || []);
      } catch (err) {
        setError(err.message);
      }
    }

    loadResumes();
  }, []);

  // Load existing learning plans
  useEffect(() => {
    async function loadPlans() {
      try {
        const data = await apiRequest("/learning/");

        setPlans(data.plans || []);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoadingPlans(false);
      }
    }

    loadPlans();
  }, []);

  // Create learning plan
  async function handleCreatePlan() {
    if (!selectedResume) {
      setError("Please select a resume.");
      return;
    }

    setLoading(true);
    setError("");
    setMessage("");

    try {
      const data = await apiRequest("/learning/create", {
        method: "POST",
        body: JSON.stringify({
          resume_id: selectedResume,
        }),
      });

      setMessage("Learning plan created successfully.");

      setPlans((previousPlans) => [
        {
          _id: data.learning_id,
          resume_id: selectedResume,
          learning_plan: data.learning_plan,
        },
        ...previousPlans,
      ]);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  // Mark topic as completed
  async function handleCompleteTopic(learningId, topicIndex) {
    try {
      await apiRequest(
        `/learning/${learningId}/complete/${topicIndex}`,
        {
          method: "PATCH",
        }
      );

      setPlans((previousPlans) =>
        previousPlans.map((plan) => {
          if (plan._id !== learningId) {
            return plan;
          }

          return {
            ...plan,
            learning_plan: plan.learning_plan.map((topic, index) =>
              index === topicIndex
                ? { ...topic, completed: true }
                : topic
            ),
          };
        })
      );
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="dashboard-panel">
      <h2>Learning Plans</h2>

      <p>
        Generate an AI learning plan based on the skill gaps found in
        your resume.
      </p>

      {/* Resume selection */}
      <div className="learning-selection">
        <label>Select Resume</label>

        <select
          value={selectedResume}
          onChange={(e) => setSelectedResume(e.target.value)}
        >
          <option value="">Select a resume</option>

          {resumes.map((resume) => (
            <option key={resume._id} value={resume._id}>
              {resume.filename ||
                resume.original_filename ||
                resume._id}
            </option>
          ))}
        </select>

        <button
          onClick={handleCreatePlan}
          disabled={loading}
        >
          {loading
            ? "Generating..."
            : "Generate Learning Plan"}
        </button>
      </div>

      {/* Error message */}
      {error && (
        <p className="error-message">
          {error}
        </p>
      )}

      {/* Success message */}
      {message && (
        <p className="success-message">
          {message}
        </p>
      )}

      {/* Existing plans */}
      {loadingPlans ? (
        <p>Loading learning plans...</p>
      ) : plans.length === 0 ? (
        <p>No learning plans created yet.</p>
      ) : (
        <div className="learning-plans">
          {plans.map((plan) => (
            <div
              className="learning-plan-card"
              key={plan._id}
            >
              <h3>Learning Plan</h3>

              {plan.learning_plan?.map((topic, index) => (
                <div
                  className="learning-topic"
                  key={index}
                >
                  <div>
                    <h4>
                      {topic.title ||
                        topic.topic ||
                        `Topic ${index + 1}`}
                    </h4>

                    <p>
                      {topic.description ||
                        "No description available."}
                    </p>
                  </div>

                  {topic.completed ? (
                    <span className="completed-label">
                      Completed
                    </span>
                  ) : (
                    <button
                      onClick={() =>
                        handleCompleteTopic(
                          plan._id,
                          index
                        )
                      }
                    >
                      Mark Complete
                    </button>
                  )}
                </div>
              ))}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default LearningPlans;