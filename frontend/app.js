const API_BASE = "http://localhost:8000";
let token = "";
let chart;
let cameraStream;
let faceDetector;
let engagementTimer;
let interviewStartTime;
let speechRecognizer;
let transcriptText = "";
let visibleFaceFrames = 0;
let totalFrames = 0;

const smartMetrics = {
  camera_engagement_score: null,
  speech_pace_wpm: null,
  filler_word_ratio: null,
  response_duration_sec: null,
};

// ========== UI UTILITIES ==========
function showNotification(message, type = 'info') {
  const notification = document.createElement('div');
  notification.className = `notification notification-${type}`;
  notification.innerHTML = `
    <svg class="notification-icon" viewBox="0 0 20 20" fill="currentColor">
      ${type === 'success' ? '<path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"/>' : 
       type === 'error' ? '<path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"/>' :
       '<path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z"/>'}
    </svg>
    <span>${message}</span>
  `;
  document.body.appendChild(notification);
  setTimeout(() => notification.classList.add('show'), 10);
  setTimeout(() => {
    notification.classList.remove('show');
    setTimeout(() => notification.remove(), 300);
  }, 3000);
}

function setAuthStatus(message, isError = false) {
  const statusEl = document.getElementById("authStatus");
  const navStatusEl = document.getElementById("navAuthStatus");
  const statusDot = document.getElementById("statusDot");
  
  statusEl.innerHTML = `
    <svg class="status-icon" viewBox="0 0 20 20" fill="currentColor">
      ${isError ? 
        '<path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"/>' :
        '<path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"/>'}
    </svg>
    <span>${message}</span>
  `;
  statusEl.className = `status-message ${isError ? 'error' : 'success'}`;
  
  navStatusEl.textContent = isError ? "Authentication failed" : (token ? "Logged in" : "Not logged in");
  statusDot.className = `status-dot ${token && !isError ? 'active' : ''}`;
}

async function authRequest(path, payload) {
  const response = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

function updateSmartMetricsUI() {
  document.getElementById("engagementScore").innerText =
    smartMetrics.camera_engagement_score === null ? "-" : `${smartMetrics.camera_engagement_score}%`;
  document.getElementById("speechPace").innerText =
    smartMetrics.speech_pace_wpm === null ? "-" : `${smartMetrics.speech_pace_wpm} WPM`;
  document.getElementById("fillerRatio").innerText =
    smartMetrics.filler_word_ratio === null ? "-" : `${(smartMetrics.filler_word_ratio * 100).toFixed(1)}%`;
  document.getElementById("interviewDuration").innerText =
    smartMetrics.response_duration_sec === null ? "-" : `${smartMetrics.response_duration_sec}s`;
}

// ========== CAMERA & INTERVIEW ==========
async function startCamera() {
  const status = document.getElementById("smartStatus");
  const overlay = document.getElementById("videoOverlay");
  try {
    cameraStream = await navigator.mediaDevices.getUserMedia({ video: true, audio: true });
    document.getElementById("cameraPreview").srcObject = cameraStream;
    if (overlay) overlay.style.opacity = '0';
    setTimeout(() => overlay && (overlay.style.display = 'none'), 300);

    if ("FaceDetector" in window) {
      faceDetector = new FaceDetector({ fastMode: true, maxDetectedFaces: 1 });
      status.innerHTML = `
        <svg class="status-icon" viewBox="0 0 20 20" fill="currentColor">
          <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"/>
        </svg>
        <span>Camera active • Face detection ready</span>
      `;
      status.className = "status-message success";
    } else {
      faceDetector = null;
      status.innerHTML = `
        <svg class="status-icon" viewBox="0 0 20 20" fill="currentColor">
          <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z"/>
        </svg>
        <span>Camera active • Face detection unavailable</span>
      `;
      status.className = "status-message";
    }
    showNotification("Camera started successfully", "success");
  } catch (err) {
    status.innerHTML = `
      <svg class="status-icon" viewBox="0 0 20 20" fill="currentColor">
        <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"/>
      </svg>
      <span>Camera error: ${err.message}</span>
    `;
    status.className = "status-message error";
    showNotification("Failed to access camera", "error");
  }
}

function startSpeechRecognition() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    const status = document.getElementById("smartStatus");
    status.innerHTML = `
      <svg class="status-icon" viewBox="0 0 20 20" fill="currentColor">
        <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"/>
      </svg>
      <span>Speech recognition not supported</span>
    `;
    status.className = "status-message error";
    showNotification("Speech recognition not supported in this browser", "error");
    return;
  }

  speechRecognizer = new SpeechRecognition();
  speechRecognizer.continuous = true;
  speechRecognizer.interimResults = true;
  speechRecognizer.lang = "en-US";

  speechRecognizer.onresult = (event) => {
    let finalText = "";
    for (let i = event.resultIndex; i < event.results.length; i++) {
      const segment = event.results[i][0].transcript;
      if (event.results[i].isFinal) {
        finalText += `${segment} `;
      }
    }
    if (finalText) {
      transcriptText += finalText;
      document.getElementById("smartTranscript").value = transcriptText.trim();
    }
  };

  speechRecognizer.onerror = () => {
    const status = document.getElementById("smartStatus");
    status.innerHTML = `
      <svg class="status-icon" viewBox="0 0 20 20" fill="currentColor">
        <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z"/>
      </svg>
      <span>Speech recognition interrupted</span>
    `;
    status.className = "status-message";
  };

  speechRecognizer.start();
  showNotification("Voice recording started", "success");
}

function startEngagementTracking() {
  visibleFaceFrames = 0;
  totalFrames = 0;

  const video = document.getElementById("cameraPreview");
  if (engagementTimer) clearInterval(engagementTimer);

  engagementTimer = setInterval(async () => {
    totalFrames += 1;
    if (!faceDetector || !video.videoWidth) {
      return;
    }
    try {
      const faces = await faceDetector.detect(video);
      if (faces.length > 0) {
        visibleFaceFrames += 1;
      }
    } catch {
      // ignore frame-level detector errors
    }
  }, 800);
}

function computeSpeechMetrics() {
  const text = transcriptText.trim();
  const words = text ? text.split(/\s+/).filter(Boolean) : [];
  const fillerWords = new Set(["um", "uh", "like", "you know", "basically", "actually"]);

  let fillerCount = 0;
  words.forEach((word) => {
    const clean = word.toLowerCase().replace(/[^a-z]/g, "");
    if (fillerWords.has(clean)) fillerCount += 1;
  });

  const elapsedSec = Math.max(1, Math.round((Date.now() - interviewStartTime) / 1000));
  const wpm = Math.round((words.length / elapsedSec) * 60 * 100) / 100;
  const fillerRatio = words.length ? Math.round((fillerCount / words.length) * 1000) / 1000 : 0;
  const engagementScore = totalFrames ? Math.round((visibleFaceFrames / totalFrames) * 100) : 50;

  smartMetrics.camera_engagement_score = engagementScore;
  smartMetrics.speech_pace_wpm = wpm;
  smartMetrics.filler_word_ratio = fillerRatio;
  smartMetrics.response_duration_sec = elapsedSec;

  updateSmartMetricsUI();
}

function startSmartInterview() {
  if (!cameraStream) {
    showNotification("Please start the camera first", "error");
    return;
  }

  transcriptText = "";
  document.getElementById("smartTranscript").value = "";
  interviewStartTime = Date.now();
  startSpeechRecognition();
  startEngagementTracking();
  
  const status = document.getElementById("smartStatus");
  status.innerHTML = `
    <svg class="status-icon" viewBox="0 0 20 20" fill="currentColor">
      <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2z"/>
    </svg>
    <span>Recording in progress...</span>
  `;
  status.className = "status-message success";
  showNotification("Smart interview started", "success");
}

function stopSmartInterview() {
  if (speechRecognizer) {
    speechRecognizer.stop();
  }
  if (engagementTimer) {
    clearInterval(engagementTimer);
    engagementTimer = null;
  }

  computeSpeechMetrics();
  const status = document.getElementById("smartStatus");
  status.innerHTML = `
    <svg class="status-icon" viewBox="0 0 20 20" fill="currentColor">
      <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"/>
    </svg>
    <span>Interview complete • Metrics calculated</span>
  `;
  status.className = "status-message success";

  if (!document.getElementById("answers").value.trim()) {
    document.getElementById("answers").value = document.getElementById("smartTranscript").value;
  }
  
  showNotification("Interview stopped successfully", "success");
}

// ========== EVENT LISTENERS ==========
document.getElementById("startCameraBtn").addEventListener("click", startCamera);
document.getElementById("startInterviewBtn").addEventListener("click", startSmartInterview);
document.getElementById("stopInterviewBtn").addEventListener("click", stopSmartInterview);

document.getElementById("registerBtn").addEventListener("click", async () => {
  const btn = document.getElementById("registerBtn");
  const originalText = btn.innerHTML;
  try {
    btn.disabled = true;
    btn.innerHTML = `
      <svg class="btn-icon spin" viewBox="0 0 20 20" fill="currentColor">
        <path fill-rule="evenodd" d="M4 2a1 1 0 011 1v2.101a7.002 7.002 0 0111.601 2.566 1 1 0 11-1.885.666A5.002 5.002 0 005.999 7H9a1 1 0 010 2H4a1 1 0 01-1-1V3a1 1 0 011-1zm.008 9.057a1 1 0 011.276.61A5.002 5.002 0 0014.001 13H11a1 1 0 110-2h5a1 1 0 011 1v5a1 1 0 11-2 0v-2.101a7.002 7.002 0 01-11.601-2.566 1 1 0 01.61-1.276z"/>
      </svg>
      Creating account...
    `;
    
    const payload = {
      full_name: document.getElementById("fullName").value,
      email: document.getElementById("email").value,
      password: document.getElementById("password").value,
    };
    const data = await authRequest("/api/auth/register", payload);
    token = data.access_token;
    setAuthStatus("Account created successfully!", false);
    showNotification("Registration successful! You're now logged in.", "success");
  } catch (err) {
    setAuthStatus(`Registration failed: ${err.message}`, true);
    showNotification("Registration failed", "error");
  } finally {
    btn.disabled = false;
    btn.innerHTML = originalText;
  }
});

document.getElementById("loginBtn").addEventListener("click", async () => {
  const btn = document.getElementById("loginBtn");
  const originalText = btn.innerHTML;
  try {
    btn.disabled = true;
    btn.innerHTML = `
      <svg class="btn-icon spin" viewBox="0 0 20 20" fill="currentColor">
        <path fill-rule="evenodd" d="M4 2a1 1 0 011 1v2.101a7.002 7.002 0 0111.601 2.566 1 1 0 11-1.885.666A5.002 5.002 0 005.999 7H9a1 1 0 010 2H4a1 1 0 01-1-1V3a1 1 0 011-1zm.008 9.057a1 1 0 011.276.61A5.002 5.002 0 0014.001 13H11a1 1 0 110-2h5a1 1 0 011 1v5a1 1 0 11-2 0v-2.101a7.002 7.002 0 01-11.601-2.566 1 1 0 01.61-1.276z"/>
      </svg>
      Signing in...
    `;
    
    const payload = {
      email: document.getElementById("email").value,
      password: document.getElementById("password").value,
    };
    const data = await authRequest("/api/auth/login", payload);
    token = data.access_token;
    setAuthStatus("Logged in successfully!", false);
    showNotification("Welcome back!", "success");
  } catch (err) {
    setAuthStatus(`Login failed: ${err.message}`, true);
    showNotification("Login failed", "error");
  } finally {
    btn.disabled = false;
    btn.innerHTML = originalText;
  }
});

document.getElementById("analyzeBtn").addEventListener("click", async () => {
  const analyzeBtn = document.getElementById("analyzeBtn");
  const originalText = analyzeBtn.innerHTML;
  
  if (!token) {
    showNotification("Please log in first", "error");
    return;
  }

  const fileInput = document.getElementById("resumeFile");
  if (!fileInput.files.length) {
    showNotification("Please upload a resume file", "error");
    return;
  }

  const formData = new FormData();
  formData.append("resume_file", fileInput.files[0]);
  formData.append("answers_text", document.getElementById("answers").value);
  formData.append("job_description", document.getElementById("jobDescription").value);
  formData.append("github_username", document.getElementById("githubUsername").value);
  if (smartMetrics.camera_engagement_score !== null) {
    formData.append("camera_engagement_score", String(smartMetrics.camera_engagement_score));
  }
  if (smartMetrics.speech_pace_wpm !== null) {
    formData.append("speech_pace_wpm", String(smartMetrics.speech_pace_wpm));
  }
  if (smartMetrics.filler_word_ratio !== null) {
    formData.append("filler_word_ratio", String(smartMetrics.filler_word_ratio));
  }
  if (smartMetrics.response_duration_sec !== null) {
    formData.append("response_duration_sec", String(smartMetrics.response_duration_sec));
  }

  try {
    analyzeBtn.disabled = true;
    analyzeBtn.innerHTML = `
      <svg class="btn-icon spin" viewBox="0 0 20 20" fill="currentColor">
        <path fill-rule="evenodd" d="M4 2a1 1 0 011 1v2.101a7.002 7.002 0 0111.601 2.566 1 1 0 11-1.885.666A5.002 5.002 0 005.999 7H9a1 1 0 010 2H4a1 1 0 01-1-1V3a1 1 0 011-1zm.008 9.057a1 1 0 011.276.61A5.002 5.002 0 0014.001 13H11a1 1 0 110-2h5a1 1 0 011 1v5a1 1 0 11-2 0v-2.101a7.002 7.002 0 01-11.601-2.566 1 1 0 01.61-1.276z"/>
      </svg>
      <span>Analyzing...</span>
    `;

    const response = await fetch(`${API_BASE}/api/analyze`, {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
      body: formData,
    });

    if (!response.ok) {
      const errorText = await response.text();
      showNotification(`Analysis failed: ${errorText}`, "error");
      return;
    }

    const data = await response.json();
    
    // Animate the probability value
    const probEl = document.getElementById("probability");
    const techEl = document.getElementById("technical");
    const commEl = document.getElementById("communication");
    const probBar = document.getElementById("probabilityBar");
    
    animateValue(probEl, 0, Math.round(data.selection_probability), 1500);
    animateValue(techEl, 0, Math.round(data.technical_score), 1500);
    animateValue(commEl, 0, Math.round(data.communication_score), 1500);
    
    if (probBar) {
      probBar.style.width = `${data.selection_probability}%`;
    }

    const suggestions = document.getElementById("suggestions");
    const suggestionsEmpty = document.getElementById("suggestionsEmpty");
    
    suggestions.innerHTML = "";
    if (data.improvement_suggestions && data.improvement_suggestions.length > 0) {
      suggestionsEmpty.style.display = "none";
      data.improvement_suggestions.forEach((item, index) => {
        const li = document.createElement("li");
        li.textContent = item;
        li.style.animation = `fadeIn 0.5s ease-out ${index * 0.1}s backwards`;
        suggestions.appendChild(li);
      });
    } else {
      suggestionsEmpty.style.display = "flex";
    }

    // Update chart
    const ctx = document.getElementById("scoreChart");
    if (chart) chart.destroy();

    chart = new Chart(ctx, {
      type: "bar",
      data: {
        labels: ["Technical", "Communication", "Selection %"],
        datasets: [{
          label: "Candidate Scores",
          data: [data.technical_score, data.communication_score, data.selection_probability],
          backgroundColor: [
            "rgba(37, 99, 235, 0.8)",
            "rgba(5, 150, 105, 0.8)",
            "rgba(124, 58, 237, 0.8)"
          ],
          borderColor: [
            "rgb(37, 99, 235)",
            "rgb(5, 150, 105)",
            "rgb(124, 58, 237)"
          ],
          borderWidth: 2,
          borderRadius: 8
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: true,
        plugins: {
          legend: {
            display: false
          },
          tooltip: {
            backgroundColor: 'rgba(17, 24, 39, 0.95)',
            padding: 12,
            titleFont: { size: 14, weight: 'bold' },
            bodyFont: { size: 13 },
            borderColor: 'rgba(229, 231, 235, 0.2)',
            borderWidth: 1,
            cornerRadius: 8
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            max: 100,
            ticks: {
              font: { size: 12 },
              color: '#6b7280'
            },
            grid: {
              color: 'rgba(229, 231, 235, 0.5)'
            }
          },
          x: {
            ticks: {
              font: { size: 12, weight: '600' },
              color: '#374151'
            },
            grid: {
              display: false
            }
          }
        },
        animation: {
          duration: 1500,
          easing: 'easeInOutQuart'
        }
      }
    });
    
    showNotification("Analysis complete!", "success");
    
    // Scroll to results
    document.querySelector('.card-sticky').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    
  } catch (error) {
    showNotification(`Error: ${error.message}`, "error");
  } finally {
    analyzeBtn.disabled = false;
    analyzeBtn.innerHTML = originalText;
  }
});

// ========== HELPER FUNCTIONS ==========
function animateValue(element, start, end, duration) {
  const range = end - start;
  const increment = range / (duration / 16);
  let current = start;
  
  const timer = setInterval(() => {
    current += increment;
    if ((increment > 0 && current >= end) || (increment < 0 && current <= end)) {
      current = end;
      clearInterval(timer);
    }
    element.textContent = Math.round(current);
  }, 16);
}

// File input display
document.getElementById("resumeFile").addEventListener("change", function(e) {
  const fileName = e.target.files[0]?.name;
  if (fileName) {
    const label = this.nextElementSibling;
    const textSpan = label.querySelector('.file-upload-text');
    if (textSpan) {
      textSpan.textContent = fileName;
      showNotification(`File selected: ${fileName}`, "success");
    }
  }
});

// Add notification styles
const style = document.createElement('style');
style.textContent = `
  .notification {
    position: fixed;
    bottom: 2rem;
    right: 2rem;
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 1rem 1.5rem;
    background: white;
    border-radius: 12px;
    box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
    border: 2px solid;
    font-weight: 600;
    font-size: 0.9375rem;
    transform: translateY(100px);
    opacity: 0;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    z-index: 1000;
    max-width: 400px;
  }
  
  .notification.show {
    transform: translateY(0);
    opacity: 1;
  }
  
  .notification-icon {
    width: 24px;
    height: 24px;
    flex-shrink: 0;
  }
  
  .notification-success {
    border-color: #10b981;
    color: #065f46;
    background: linear-gradient(135deg, #d1fae5, #a7f3d0);
  }
  
  .notification-error {
    border-color: #ef4444;
    color: #991b1b;
    background: linear-gradient(135deg, #fee2e2, #fecaca);
  }
  
  .notification-info {
    border-color: #3b82f6;
    color: #1e40af;
    background: linear-gradient(135deg, #dbeafe, #bfdbfe);
  }
  
  @keyframes spin {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
  }
  
  .spin {
    animation: spin 1s linear infinite;
  }
  
  @media (max-width: 768px) {
    .notification {
      bottom: 1rem;
      right: 1rem;
      left: 1rem;
      max-width: none;
    }
  }
`;
document.head.appendChild(style);
