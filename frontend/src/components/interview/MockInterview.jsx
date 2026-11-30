
import { useState } from "react";
import CreateInterview from "./CreateInterview";
import InterviewQuestions from "./InterviewQuestions";
import InterviewFeedback from "./InterviewFeedback";
import InterviewHistory from "./InterviewHistory";

function MockInterview() {
  const [activeInterview, setActiveInterview] = useState(null);
  const [selectedInterviewId, setSelectedInterviewId] = useState(null);
  const [activeView, setActiveView] = useState("create");

  function handleInterviewCreated(data) {
    setActiveInterview(data);
    setSelectedInterviewId(data.interview_id);
    setActiveView("questions");
  }

  function handleHistorySelect(interview) {
    setActiveInterview(null);
    setSelectedInterviewId(interview._id);
    setActiveView("feedback");
  }

  return (
    <div>
      <div className="interview-navigation">
        <button onClick={() => setActiveView("create")}>
          Create Interview
        </button>

        <button onClick={() => setActiveView("history")}>
          Interview History
        </button>

        {selectedInterviewId && (
          <button onClick={() => setActiveView("feedback")}>
            View Results
          </button>
        )}
      </div>

      {activeView === "create" && (
        <CreateInterview onInterviewCreated={handleInterviewCreated} />
      )}

      {activeView === "questions" && activeInterview && (
        <InterviewQuestions interview={activeInterview} />
      )}

      {activeView === "history" && (
        <InterviewHistory onSelectInterview={handleHistorySelect} />
      )}

      {activeView === "feedback" && selectedInterviewId && (
        <InterviewFeedback interviewId={selectedInterviewId} />
      )}
    </div>
  );
}

export default MockInterview;
