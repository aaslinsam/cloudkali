import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import '../App.css';

const Lab: React.FC = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const [sessionUrl, setSessionUrl] = useState<string>('');
  const [sessionId, setSessionId] = useState<string>('');

  useEffect(() => {
    // Get URL and session ID from query params
    const url = searchParams.get('url');
    const session = searchParams.get('session');
    
    if (url && session) {
      setSessionUrl(decodeURIComponent(url));
      setSessionId(session);
    } else {
      // If no params provided, check localStorage
      const storedSession = localStorage.getItem('active_session');
      if (storedSession) {
        const sessionData = JSON.parse(storedSession);
        setSessionUrl(sessionData.novnc_url);
        setSessionId(sessionData.session_id);
      } else {
        // No session found, redirect to dashboard
        navigate('/dashboard');
      }
    }
  }, [searchParams, navigate]);

  const handleDisconnect = async () => {
    try {
      if (sessionId) {
        await fetch(`/sessions/${sessionId}`, {
          method: 'DELETE',
        });
      }
    } catch (err) {
      console.error('Failed to disconnect session:', err);
    }

    // Clear session and redirect to dashboard
    localStorage.removeItem('active_session');
    navigate('/dashboard');
  };

  if (!sessionUrl) {
    return (
      <div className="app-container">
        <div className="loading-container">
          <div className="spinner"></div>
          <p>Loading your lab environment...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="app-container">
      <div className="lab-layout">
        {/* Top Bar */}
        <header className="lab-header">
          <div className="lab-header-left">
            <h1 className="lab-logo">Cloud OS</h1>
            <span className="lab-session-id">Session: {sessionId.substring(0, 8)}</span>
          </div>
          <div className="lab-header-right">
            <button className="disconnect-button" onClick={handleDisconnect}>
              Disconnect
            </button>
          </div>
        </header>

        {/* Lab Content */}
        <main className="lab-content">
          <iframe
            src={`${sessionUrl}?autoconnect=true&reconnect=true`}
            className="vnc-iframe"
            title="Cloud OS Lab Environment"
            frameBorder="0"
            allowFullScreen
            sandbox="allow-scripts allow-same-origin allow-forms allow-popups allow-modals"
          />
        </main>
      </div>
    </div>
  );
};

export default Lab;
