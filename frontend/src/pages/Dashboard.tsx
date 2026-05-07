import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import '../App.css';

interface Session {
  session_id: string;
  novnc_url: string;
  os_type: string;
  created_at: string;
}

interface CreateSessionResponse {
  session_id: string;
  novnc_url: string;
}

const Dashboard: React.FC = () => {
  const [username, setUsername] = useState<string>('');
  const [sessions, setSessions] = useState<Session[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  useEffect(() => {
    // Set default username without authentication
    setUsername('Guest User');
  }, []);

  const handleLogout = () => {
    // Clear local storage and refresh
    localStorage.clear();
    window.location.reload();
  };

  const handleLaunchLab = async (osType: string) => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/sessions', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ os_type: osType }),
      });

      if (!response.ok) {
        throw new Error('Failed to create session');
      }

      const data: CreateSessionResponse = await response.json();
      
      // Save session to localStorage
      const sessionData: Session = {
        session_id: data.session_id,
        novnc_url: data.novnc_url,
        os_type: osType,
        created_at: new Date().toISOString()
      };
      localStorage.setItem('active_session', JSON.stringify(sessionData));
      
      // Redirect directly to VNC URL
      window.location.href = data.novnc_url;
    } catch (err) {
      setError('Failed to launch lab. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleResumeSession = (session: Session) => {
    localStorage.setItem('active_session', JSON.stringify(session));
    window.location.href = session.novnc_url;
  };

  const handleStopSession = async (sessionId: string) => {
    try {
      await fetch(`/sessions/${sessionId}`, {
        method: 'DELETE',
      });

      // Remove from localStorage and refresh sessions
      localStorage.removeItem('active_session');
      setSessions(sessions.filter(s => s.session_id !== sessionId));
    } catch (err) {
      setError('Failed to stop session.');
    }
  };

  const getActiveSession = (): Session | null => {
    const stored = localStorage.getItem('active_session');
    return stored ? JSON.parse(stored) : null;
  };

  const activeSession = getActiveSession();

  return (
    <div className="app-container">
      <div className="dashboard-layout">
        {/* Navigation Bar */}
        <nav className="dashboard-nav">
          <div className="nav-left">
            <h1 className="nav-logo">Cloud OS</h1>
          </div>
          <div className="nav-right">
            <span className="nav-username">{username}</span>
            <button className="logout-button" onClick={handleLogout}>
              Logout
            </button>
          </div>
        </nav>

        {/* Main Content */}
        <div className="dashboard-main">
          {/* Welcome Section */}
          <div className="welcome-section">
            <h2 className="welcome-title">Welcome back, {username}</h2>
            <p className="welcome-subtitle">Choose your operating system environment</p>
          </div>

          {/* Error Message */}
          {error && <div className="error-message">{error}</div>}

          {/* Active Session Card */}
          {activeSession && (
            <div className="session-card active">
              <div className="session-info">
                <h3>Session Active</h3>
                <p className="session-id">ID: {activeSession.session_id.substring(0, 8)}</p>
                <p className="session-os">{activeSession.os_type.toUpperCase()}</p>
              </div>
              <div className="session-actions">
                <button 
                  className="resume-button"
                  onClick={() => handleResumeSession(activeSession)}
                >
                  Resume
                </button>
                <button 
                  className="stop-button"
                  onClick={() => handleStopSession(activeSession.session_id)}
                >
                  Stop
                </button>
              </div>
            </div>
          )}

          {/* OS Cards */}
          <div className="os-cards">
            {/* Kali Linux Card */}
            <div className="os-card kali">
              <div className="os-header">
                <h3 className="os-title">Kali Linux</h3>
                <div className="os-accent kali-accent"></div>
              </div>
              <p className="os-description">
                Advanced penetration testing and security auditing Linux distribution with 600+ tools.
              </p>
              <button 
                className="launch-button"
                onClick={() => handleLaunchLab('kali')}
                disabled={loading}
              >
                {loading ? 'Launching...' : 'Launch Lab'}
              </button>
            </div>

            {/* Windows Card */}
            <div className="os-card windows">
              <div className="os-header">
                <h3 className="os-title">Windows 11</h3>
                <div className="os-badge">Coming Soon</div>
              </div>
              <p className="os-description">
                Full Windows desktop environment with Microsoft Office and development tools.
              </p>
              <button className="launch-button" disabled>
                Coming Soon
              </button>
            </div>
          </div>

          {/* Loading Spinner */}
          {loading && (
            <div className="loading-overlay">
              <div className="spinner"></div>
              <p>Creating your lab environment...</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
