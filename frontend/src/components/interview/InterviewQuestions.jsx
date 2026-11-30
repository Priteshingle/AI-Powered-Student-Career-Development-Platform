
import { useState } from "react";
import { apiRequest } from "../../service/api";

function InterviewQuestions({ interview }) {
  const [answers, setAnswers] = useState({});
  const [feedbacks, setFeedbacks] = useState({});
  const [loadingIndex, setLoadingIndex] = useState(null);
  const [errors, setErrors] = useState({});

  async function handleSubmit(index) {
    const answer = answers[index]?.trim();

    if (!answer) {
      setErrors((prev) => ({
        ...prev,
        [index]: "Please enter your answer.",
      }));
      return;
    }

    setLoadingIndex(index);

    setErrors((prev) => ({
      ...prev,
      [index]: "",
    }));

    try {
      const data = await apiRequest(
        `/interviews/${interview.interview_id}/answer`,
        {
          method: "POST",
          body: JSON.stringify({
            question_index: index,
            answer: answer,
          }),
        }
      );

      setFeedbacks((prev) => ({
        ...prev,
        [index]: data.feedback,
      }));
    } catch (err) {
      setErrors((prev) => ({
        ...prev,
        [index]: err.message,
      }));
    } finally {
      setLoadingIndex(null);
    }
  }

  return (
    <div className="dashboard-panel">
      <h2>Interview Questions</h2>

      <p>
        Job Role: {interview.job_role}
      </p>

      {interview.questions.map((item, index) => (
        <div className="question-card" key={index}>
          <h3>Question {index + 1}</h3>

          <p>{item.question}</p>

          <textarea
            rows="5"
            placeholder="Write your answer here..."
            value={answers[index] || ""}
            disabled={Boolean(feedbacks[index])}
            onChange={(e) =>
              setAnswers((prev) => ({
                ...prev,
                [index]: e.target.value,
              }))
            }
          />

          {errors[index] && (
            <p className="error">{errors[index]}</p>
          )}

          {!feedbacks[index] ? (
            <button
              onClick={() => handleSubmit(index)}
              disabled={loadingIndex === index}
            >
              {loadingIndex === index
                ? "Evaluating..."
                : "Submit Answer"}
            </button>
          ) : (
            <div className="feedback-card">
              <h4>AI Feedback</h4>
              <pre>
                {JSON.stringify(feedbacks[index], null, 2)}
              </pre>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}

export default InterviewQuestions;
