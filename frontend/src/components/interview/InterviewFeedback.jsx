
import { useEffect, useState } from "react";
import { apiRequest } from "../../service/api";

function InterviewFeedback({ interviewId }) {
  const [results, setResults] = useState(null);
  const [score, setScore] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadResults() {
      setLoading(true);
      setError("");

      try {
        const [resultData, scoreData] = await Promise.all([
          apiRequest(`/interviews/${interviewId}/results`),
          apiRequest(`/interviews/${interviewId}/score`),
        ]);

        setResults(resultData);
        setScore(scoreData);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }

    loadResults();
  }, [interviewId]);

  if (loading) return <p>Loading interview results...</p>;
  if (error) return <p className="error">{error}</p>;
  if (!results) return null;

  return (
    <div className="dashboard-panel">
      <h2>Interview Results</h2>

      <p>Job Role: {results.job_role}</p>

      <div className="interview-score">
        <h3>Average Score</h3>
        <h2>{score?.average_score ?? 0} / 10</h2>
        <p>
          Answered: {results.answered_questions} / {results.total_questions}
        </p>
      </div>

      <h3>Answer Feedback</h3>

      {results.results.map((item, index) => (
        <div className="question-card" key={index}>
          <h4>Question {index + 1}</h4>

          <p>{item.question}</p>

          <h4>Your Answer</h4>
          <p>{item.answer}</p>

          <h4>AI Feedback</h4>

          <pre>
            {JSON.stringify(item.feedback, null, 2)}
          </pre>
        </div>
      ))}
    </div>
  );
}

export default InterviewFeedback;
