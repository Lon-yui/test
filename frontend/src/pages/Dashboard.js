import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import '../styles/Dashboard.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

function Dashboard() {
  const [user, setUser] = useState(null);
  const [progress, setProgress] = useState(null);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    const fetchData = async () => {
      try {
        const storedUser = JSON.parse(localStorage.getItem('user'));
        setUser(storedUser);

        const token = localStorage.getItem('accessToken');
        const headers = { Authorization: `Bearer ${token}` };

        if (storedUser.user_type === 'student') {
          const [progressRes, summaryRes] = await Promise.all([
            axios.get(`${API_URL}/progress/student/${storedUser.id}`, { headers }),
            axios.get(`${API_URL}/progress/student/${storedUser.id}/summary`, { headers }),
          ]);

          setProgress(progressRes.data);
          setSummary(summaryRes.data);
        }
      } catch (err) {
        setError(err.message);
        if (err.response?.status === 401) {
          localStorage.removeItem('accessToken');
          localStorage.removeItem('user');
          navigate('/login');
        }
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [navigate]);

  const handleLogout = () => {
    localStorage.removeItem('accessToken');
    localStorage.removeItem('refreshToken');
    localStorage.removeItem('user');
    navigate('/login');
  };

  const handlePracticeTopic = (topicId) => {
    navigate(`/question/${topicId}`);
  };

  if (loading) {
    return <div className="dashboard-container"><p>Loading...</p></div>;
  }

  return (
    <div className="dashboard-container">
      <nav className="navbar">
        <h1>Thinka Clone</h1>
        <ul className="nav-links">
          <li>Welcome, {user?.first_name}!</li>
          <li>
            <button onClick={handleLogout} className="button-secondary">
              Logout
            </button>
          </li>
        </ul>
      </nav>

      <div className="container">
        {error && <div className="alert alert-error">{error}</div>}

        {user?.user_type === 'student' && (
          <>
            <div className="stats-grid">
              <div className="stat-card">
                <h3>Total Questions</h3>
                <p className="stat-value">{summary?.total_submissions || 0}</p>
              </div>
              <div className="stat-card">
                <h3>Correct Answers</h3>
                <p className="stat-value">{summary?.correct_answers || 0}</p>
              </div>
              <div className="stat-card">
                <h3>Accuracy</h3>
                <p className="stat-value">{summary?.accuracy_percentage || 0}%</p>
              </div>
              <div className="stat-card">
                <h3>Topics Studied</h3>
                <p className="stat-value">{summary?.topics_studied || 0}</p>
              </div>
            </div>

            <div className="card">
              <h2>Your Progress by Topic</h2>
              {progress && progress.length > 0 ? (
                <div className="progress-list">
                  {progress.map((item) => (
                    <div key={item.id} className="progress-item">
                      <div className="progress-info">
                        <h3>{item.topic_name}</h3>
                        <p>{item.subject_name}</p>
                        <p>
                          Attempted: {item.questions_attempted} | Correct:{' '}
                          {item.questions_correct}
                        </p>
                      </div>
                      <div className="progress-bar-container">
                        <div
                          className="progress-bar"
                          style={{ width: `${item.mastery_level}%` }}
                        />
                        <span className="mastery-label">{item.mastery_level.toFixed(1)}%</span>
                      </div>
                      <button
                        onClick={() => handlePracticeTopic(item.topic_id)}
                        className="button-primary"
                      >
                        Practice
                      </button>
                    </div>
                  ))}
                </div>
              ) : (
                <p>No progress data yet. Start practicing!</p>
              )}
            </div>
          </>
        )}

        {user?.user_type === 'teacher' && (
          <div className="card">
            <h2>Teacher Dashboard</h2>
            <p>Welcome, {user.first_name}! This is the teacher dashboard.</p>
            <p>Features coming soon: Class management, Assignment creation, Student analytics</p>
          </div>
        )}

        {user?.user_type === 'parent' && (
          <div className="card">
            <h2>Parent Portal</h2>
            <p>Welcome, {user.first_name}! This is the parent portal.</p>
            <p>Features coming soon: Child progress tracking, Performance reports</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default Dashboard;
