import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import axios from 'axios';
import '../styles/QuestionPage.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

function QuestionPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [question, setQuestion] = useState(null);
  const [selectedAnswer, setSelectedAnswer] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [startTime] = useState(Date.now());

  useEffect(() => {
    const fetchQuestion = async () => {
      try {
        const token = localStorage.getItem('accessToken');
        const headers = { Authorization: `Bearer ${token}` };

        const response = await axios.get(`${API_URL}/questions/${id}`, { headers });
        setQuestion(response.data);
      } catch (err) {
        setError(err.message);
        if (err.response?.status === 401) {
          navigate('/login');
        }
      } finally {
        setLoading(false);
      }
    };

    fetchQuestion();
  }, [id, navigate]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);

    try {
      const token = localStorage.getItem('accessToken');
      const headers = { Authorization: `Bearer ${token}` };

      const timeTakenSeconds = Math.floor((Date.now() - startTime) / 1000);

      const response = await axios.post(
        `${API_URL}/submissions`,
        {
          questionId: id,
          submittedAnswer: selectedAnswer,
          timeTakenSeconds,
        },
        { headers }
      );

      setResult(response.data);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to submit answer');
    } finally {
      setSubmitting(false);
    }
  };

  const handleGoBack = () => {
    navigate('/dashboard');
  };

  if (loading) {
    return (
      <div className="question-container">
        <div className="container">
          <p>Loading question...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="question-container">
        <div className="container">
          <div className="alert alert-error">{error}</div>
          <button onClick={handleGoBack} className="button-primary">
            Go Back
          </button>
        </div>
      </div>
    );
  }

  if (!question) {
    return (
      <div className="question-container">
        <div className="container">
          <p>Question not found</p>
          <button onClick={handleGoBack} className="button-primary">
            Go Back
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="question-container">
      <nav className="navbar">
        <h1>Thinka Clone</h1>
        <button onClick={handleGoBack} className="button-secondary">
          Back to Dashboard
        </button>
      </nav>

      <div className="container">
        <div className="question-card">
          <div className="question-meta">
            <span className="difficulty-badge">{question.difficulty}</span>
            <span className="marks-badge">{question.marks} marks</span>
          </div>

          <h2>{question.question_text}</h2>

          {!result ? (
            <form onSubmit={handleSubmit}>
              {question.question_type === 'multiple_choice' && question.options && (
                <div className="options-group">
                  {question.options.map((option) => (
                    <label key={option.id} className="option-label">
                      <input
                        type="radio"
                        name="answer"
                        value={option.id}
                        checked={selectedAnswer === option.id}
                        onChange={(e) => setSelectedAnswer(e.target.value)}
                        required
                      />
                      <span>{option.option_text}</span>
                    </label>
                  ))}
                </div>
              )}

              {(question.question_type === 'short_answer' || question.question_type === 'essay') && (
                <div className="form-group">
                  <textarea
                    value={selectedAnswer}
                    onChange={(e) => setSelectedAnswer(e.target.value)}
                    placeholder="Enter your answer here..."
                    required
                    rows={question.question_type === 'essay' ? 8 : 3}
                  />
                </div>
              )}

              <button
                type="submit"
                disabled={submitting || !selectedAnswer}
                className="button-primary"
              >
                {submitting ? 'Submitting...' : 'Submit Answer'}
              </button>
            </form>
          ) : (
            <div className="result-container">
              <div className={`result-badge ${result.is_correct ? 'correct' : 'incorrect'}`}>
                {result.is_correct ? '✓ Correct!' : '✗ Incorrect'}
              </div>

              <div className="result-score">
                <p>Score: {result.score}/{question.marks}</p>
              </div>

              {question.explanation && (
                <div className="explanation-section">
                  <h3>Explanation</h3>
                  <p>{question.explanation}</p>
                </div>
              )}

              <div className="button-group">
                <button onClick={handleGoBack} className="button-primary">
                  Back to Dashboard
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default QuestionPage;
