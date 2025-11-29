import { useState, useRef, useEffect } from 'react';
import ChatMessage from './ChatMessage';
import styles from '../styles/ChatWidget.module.css';
import { v4 as uuidv4 } from 'uuid';

const BOT_AVATAR = "/bot-avatar.png";
const USER_AVATAR = "/user-avatar.png";
const NOTIF_SOUND = "/notification.mp3";

// Use environment variable with fallback
const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export default function ChatWidget({ fullPage = false }) {
  const [mounted, setMounted] = useState(false);
  const [sessionId, setSessionId] = useState(uuidv4());
  const [isOpen, setIsOpen] = useState(fullPage ? true : false);
  const [minimized, setMinimized] = useState(false);
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState("");
  const [isBotTyping, setIsBotTyping] = useState(false);
  const [darkMode, setDarkMode] = useState(false);
  const [editing, setEditing] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const inputRef = useRef(null);
  const messagesEndRef = useRef(null);

  // Initialize from localStorage after mount
  useEffect(() => {
    setMounted(true);
    if (typeof window !== "undefined") {
      // Load session ID
      let saved = localStorage.getItem("chat_session_id");
      if (!saved) {
        saved = uuidv4();
        localStorage.setItem("chat_session_id", saved);
      }
      setSessionId(saved);

      // Load messages
      const savedMessages = localStorage.getItem("chat_messages");
      if (savedMessages) {
        setMessages(JSON.parse(savedMessages));
      }

      // Load dark mode
      const savedDarkMode = localStorage.getItem("chat_darkmode");
      if (savedDarkMode === "true") {
        setDarkMode(true);
      }
    }
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isBotTyping]);

  useEffect(() => {
    if (typeof window !== "undefined") {
      localStorage.setItem("chat_messages", JSON.stringify(messages));
    }
  }, [messages]);

  useEffect(() => {
    if (typeof window !== "undefined") {
      localStorage.setItem("chat_darkmode", darkMode ? "true" : "false");
    }
  }, [darkMode]);

  useEffect(() => {
    if (!minimized && (isOpen || fullPage)) {
      setTimeout(() => { inputRef.current?.focus(); }, 200);
    }
  }, [minimized, isOpen, fullPage]);

  useEffect(() => {
    const handler = (e) => {
      if (e.key === "ArrowUp" && !inputText && messages.length > 0) {
        const lastUserMsg = [...messages].reverse().find(m => m.sender === 'user');
        if (lastUserMsg) {
          setInputText(lastUserMsg.text.replace(/ ?\[Image\]$/, ''));
          setEditing(true);
        }
      }
      if (e.key === "Enter" && !e.shiftKey && (isOpen || fullPage) && !minimized) {
        if (document.activeElement === inputRef.current) {
          e.preventDefault();
          handleSubmit();
        }
      }
      if (e.key === "Escape" && isOpen && !fullPage) {
        setIsOpen(false);
      }
    };
    window.addEventListener('keydown', handler);
    return () => window.removeEventListener('keydown', handler);
  });

  const speak = (text) => {
    if ('speechSynthesis' in window && process.env.NEXT_PUBLIC_ENABLE_SPEECH === 'true') {
      const utter = new window.SpeechSynthesisUtterance(text);
      utter.lang = 'en-US';
      utter.rate = 1.02;
      window.speechSynthesis.speak(utter);
    }
  };

  const playSound = () => {
    if (process.env.NEXT_PUBLIC_ENABLE_SOUND === 'true') {
      const snd = document.getElementById('chatSound');
      if (snd) {
        snd.currentTime = 0;
        snd.play().catch(() => { });
      }
    }
  };

  const clearChat = () => {
    setMessages([]);
    setInputText('');
    setEditing(false);
    setError(null);
    if (typeof window !== 'undefined') {
      localStorage.removeItem('chat_messages');
      // Generate and store a new session ID
      const newSessionId = uuidv4();
      setSessionId(newSessionId);
      localStorage.setItem("chat_session_id", newSessionId);
    }
  };

  const handleMinimize = () => setMinimized(true);
  const handleExpand = () => {
    setMinimized(false);
    setTimeout(() => inputRef.current?.focus(), 150);
  };

  const handleSubmit = async (e) => {
    if (e) e.preventDefault();
    if (!inputText) return;

    setLoading(true);
    setIsBotTyping(true);
    setError(null);

    let newMsgs = editing
      ? messages.slice(0, messages.length - 1)
      : [...messages];

    const newUserMsg = {
      sender: 'user',
      text: inputText,
      images: [],
      timestamp: new Date().toISOString(),
      avatar: USER_AVATAR
    };

    newMsgs = [...newMsgs, newUserMsg];
    setMessages(newMsgs);
    setEditing(false);
    playSound();

    // Add a "researching" message for long queries
    const researchingMsg = {
      sender: 'bot',
      text: '🔍 Researching your questions in the financial documents...',
      images: [],
      timestamp: new Date().toISOString(),
      avatar: BOT_AVATAR,
      isTemporary: true
    };
    setMessages(prev => [...prev, researchingMsg]);

    const formData = new FormData();
    formData.append('query', inputText);
    formData.append('session_id', sessionId);

    try {
      // Use relative URL which will be proxied by Next.js
      // Extended timeout for LLM processing (5 minutes)
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 300000); // 5 minutes

      const res = await fetch('/api/chat', {
        method: 'POST',
        body: formData,
        signal: controller.signal
      });

      clearTimeout(timeoutId);

      if (!res.ok) {
        throw new Error(`HTTP error! status: ${res.status}`);
      }

      const data = await res.json();

      setTimeout(() => {
        const newBotMsg = {
          sender: 'bot',
          text: data.message || 'I received your message but couldn\'t generate a response.',
          images: [],
          timestamp: new Date().toISOString(),
          avatar: BOT_AVATAR,
          sources: data.sources || [],
          messageId: data.message_id
        };
        // Remove temporary researching message and add real response
        setMessages(prev => prev.filter(m => !m.isTemporary).concat(newBotMsg));
        setIsBotTyping(false);
        setLoading(false);
        playSound();
        speak(data.message || '');
      }, 700);

    } catch (err) {
      console.error('Chat error:', err);
      setError(err.message);
      setMessages(prev => [...prev, {
        sender: 'bot',
        text: 'I apologize, but I\'m experiencing technical difficulties. Please try again.',
        images: [],
        timestamp: new Date().toISOString(),
        avatar: BOT_AVATAR,
        error: true
      }]);
      setIsBotTyping(false);
      setLoading(false);
      playSound();
    }

    setInputText('');
  };

  const renderLoading = () => (
    <div className={styles.botMsg}>
      <div className={`${styles.botBubble} ${styles.shimmer}`}></div>
    </div>
  );

  // Prevent hydration mismatch by not rendering until mounted
  if (!mounted) {
    return (
      <div className={`${fullPage ? styles.fullPageContainer : styles.widgetContainer}`}>
        <div className={styles.header}>
          <span style={{ fontWeight: fullPage ? '600' : '700' }}>
            {process.env.NEXT_PUBLIC_APP_NAME || 'AI Assistant'}
          </span>
        </div>
      </div>
    );
  }

  if (!isOpen && !fullPage) {
    return (
      <>
        <button
          className={styles.fabChatOpen}
          onClick={() => setIsOpen(true)}
          title="Open chat"
          aria-label="Open AI Assistant Chat"
        >
          💬
        </button>
        <audio id="chatSound" src={NOTIF_SOUND} preload="auto"></audio>
      </>
    );
  }

  return (
    <div className={`${fullPage ? styles.fullPageContainer : styles.widgetContainer} ${darkMode ? styles.dark : ''}`}>
      <audio id="chatSound" src={NOTIF_SOUND} preload="auto"></audio>
      <div className={styles.header}>
        <span style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <span style={{ fontWeight: fullPage ? '600' : '700' }}>
            {process.env.NEXT_PUBLIC_APP_NAME || 'Financial Advisor'}
          </span>
        </span>
        <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
          <button className={styles.iconBtn} title={darkMode ? "Light mode" : "Dark mode"} onClick={() => setDarkMode(dm => !dm)}>
            {darkMode ? "☀️" : "🌙"}
          </button>
          {!fullPage && <button className={styles.iconBtn} title="Minimize" onClick={handleMinimize}>🗕</button>}
          <button className={styles.iconBtn} title="New chat" onClick={clearChat}>➕</button>
          {!fullPage && <button className={styles.closeButton} onClick={() => setIsOpen(false)} title="Close">✖</button>}
        </div>
      </div>
      {!minimized && (
        <>
          <div className={styles.chatHistory}>
            {messages.length === 0 && fullPage && (
              <div style={{
                textAlign: 'center',
                marginTop: '15vh',
                color: darkMode ? '#9ca3af' : '#6b7280'
              }}>
                <h1 style={{
                  fontSize: '2rem',
                  fontWeight: '600',
                  marginBottom: '1rem',
                  color: darkMode ? '#f3f4f6' : '#111827'
                }}>
                  {process.env.NEXT_PUBLIC_APP_NAME || 'Financial Advisor'}
                </h1>
                <p style={{ fontSize: '1rem', fontWeight: '400' }}>
                  Ask me anything about investments, financial planning, or money management.
                </p>
              </div>
            )}
            {error && (
              <div className={styles.errorMessage}>
                <p>⚠️ Connection Error: {error}</p>
              </div>
            )}
            {messages.map((msg, idx) => (
              <ChatMessage
                key={idx}
                sender={msg.sender}
                text={msg.text}
                images={msg.images}
                timestamp={msg.timestamp}
                avatar={msg.avatar}
                sources={msg.sources}
                animate
              />
            ))}
            {isBotTyping && !loading && (
              <div className={styles.botMsg}>
                <div className={styles.botBubble}>
                  <span className={styles.typing}>
                    <span className={styles.dot}></span>
                    <span className={styles.dot}></span>
                    <span className={styles.dot}></span>
                  </span>
                  <span style={{ marginLeft: 7 }}>Thinking...</span>
                </div>
              </div>
            )}
            {loading && renderLoading()}
            <div ref={messagesEndRef} />
          </div>
          <form className={styles.inputForm} onSubmit={handleSubmit} autoComplete="off">
            <input
              type="text"
              placeholder={editing ? "Edit your last message..." : "Type your message..."}
              value={inputText}
              ref={inputRef}
              onChange={e => setInputText(e.target.value)}
              className={styles.textInput}
              autoFocus
              disabled={loading}
            />
            <button
              type="submit"
              className={styles.sendButton}
              aria-label="Send"
              disabled={loading || !inputText}
            >
              <span className={styles.plane}>
                <svg height="22" width="22" viewBox="0 0 22 22" fill="none">
                  <path d="M2 11L20 2L11 20L9 13L2 11Z" fill="currentColor" />
                </svg>
              </span>
            </button>
          </form>
        </>
      )}
      {minimized && (
        <button
          className={styles.expandBtn}
          onClick={handleExpand}
          aria-label="Expand Chat"
        >
          💬
        </button>
      )}
    </div>
  );
}
