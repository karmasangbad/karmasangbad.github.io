// Daily 50-MCQ Govt Exam Quiz Controller (Multi-Exam PYQ Edition)
let quizData = null;
let activeQuestions = [];
let selectedExamKey = "all";
let selectedExamLabel = "All Exams Mixed (PSC • SSC • Rail • Police)";
let currentIdx = 0;
let userAnswers = [];
let timerSeconds = 0;
let timerInterval = null;
let lastResultSummary = null;
let currentHighScore = null;

// Optional: Paste your free Firebase Realtime Database URL (without trailing slash)
// e.g. "https://your-project-default-rtdb.firebaseio.com/quiz_leaderboard"
// so high scores sync globally across all visitors worldwide.
const GLOBAL_LEADERBOARD_URL = "";

function _getLeaderboardKey() {
  const d = (quizData && quizData.date) || new Date().toISOString().slice(0, 10);
  return `${d}_${selectedExamKey}`;
}

async function refreshHighScoreBanner() {
  const key = _getLeaderboardKey();
  let best = null;

  if (GLOBAL_LEADERBOARD_URL) {
    try {
      const r = await fetch(`${GLOBAL_LEADERBOARD_URL}/${key}.json?t=${Date.now()}`);
      if (r.ok) {
        const d = await r.json();
        if (d && typeof d.score === "number") best = d;
      }
    } catch (_) {}
  }

  if (!best) {
    try {
      const raw = localStorage.getItem("ks_highscore_" + key);
      if (raw) best = JSON.parse(raw);
    } catch (_) {}
  }

  currentHighScore = best;
  const txtEl = document.getElementById("quizHighScoreText");
  if (!txtEl) return;
  if (best && best.name) {
    txtEl.textContent = `Top Scorer: ${best.name} — ${best.score}/${best.total} (${best.percent}%)`;
  } else {
    txtEl.textContent = "Top Scorer: Be the first to set today's record!";
  }
}

function _isNewHighScore(score, timeSec) {
  if (score <= 0) return false;
  if (!currentHighScore || typeof currentHighScore.score !== "number") return true;
  if (score > currentHighScore.score) return true;
  if (score === currentHighScore.score && timeSec < (currentHighScore.timeSeconds || 99999)) return true;
  return false;
}

window.saveHighScoreWinner = async function () {
  const input = document.getElementById("highScoreNameInput");
  const name = (input && input.value.trim()) || "";
  if (!name) {
    if (input) input.focus();
    return;
  }
  if (!lastResultSummary) return;

  const key = _getLeaderboardKey();
  const payload = {
    name,
    score: lastResultSummary.correct,
    total: lastResultSummary.total,
    percent: lastResultSummary.percent,
    timeSeconds: timerSeconds,
    timeStr: lastResultSummary.timeStr,
    updatedAt: new Date().toISOString()
  };

  try {
    localStorage.setItem("ks_highscore_" + key, JSON.stringify(payload));
  } catch (_) {}

  if (GLOBAL_LEADERBOARD_URL) {
    try {
      await fetch(`${GLOBAL_LEADERBOARD_URL}/${key}.json`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
    } catch (_) {}
  }

  currentHighScore = payload;
  const txtEl = document.getElementById("quizHighScoreText");
  if (txtEl) {
    txtEl.textContent = `Top Scorer: ${payload.name} — ${payload.score}/${payload.total} (${payload.percent}%)`;
  }
  closeHighScoreModal();
};

window.closeHighScoreModal = function () {
  const modal = document.getElementById("highScoreModal");
  if (modal) modal.classList.add("hidden");
};

function _syncSelectedExam() {
  if (!quizData) return;
  const sel = document.getElementById("examTypeSelect");
  selectedExamKey = (sel && sel.value) || "all";
  if (quizData.exams && quizData.exams[selectedExamKey]) {
    activeQuestions = quizData.exams[selectedExamKey].questions || [];
    selectedExamLabel = quizData.exams[selectedExamKey].label || selectedExamKey.toUpperCase();
  } else {
    activeQuestions = quizData.questions || [];
    selectedExamLabel = quizData.exam_level || "PSC / SSC / Railway / Police";
  }
}

window.onExamTypeChange = function () {
  _syncSelectedExam();
  const badge = document.getElementById("quizDateBadge");
  if (badge && quizData) {
    badge.textContent = `${selectedExamLabel} • ${quizData.display_date} • ${activeQuestions.length} MCQs`;
  }
  refreshHighScoreBanner();
};

window.onQuizDateChange = async function () {
  const dateSel = document.getElementById("quizDateSelect");
  const chosenUrl = (dateSel && dateSel.value) || "latest";
  const fetchUrl = chosenUrl === "latest" ? "/assets/data/daily_quiz.json?v=" + Date.now() : chosenUrl + "?v=" + Date.now();
  try {
    const resp = await fetch(fetchUrl);
    if (!resp.ok) throw new Error("Failed to load archived quiz");
    quizData = await resp.json();
    _syncSelectedExam();
    const badge = document.getElementById("quizDateBadge");
    if (badge && quizData) {
      badge.textContent = `${selectedExamLabel} • ${quizData.display_date} • ${activeQuestions.length} MCQs`;
    }
    refreshHighScoreBanner();
  } catch (err) {
    console.error("[DailyQuiz] Error loading selected date:", err);
  }
};

document.addEventListener("DOMContentLoaded", async () => {
  try {
    const [quizResp, archResp] = await Promise.all([
      fetch("/assets/data/daily_quiz.json?v=" + new Date().toISOString().slice(0, 10)),
      fetch("/assets/data/quiz_archive/index.json?v=" + new Date().toISOString().slice(0, 10)).catch(() => null)
    ]);
    if (!quizResp.ok) throw new Error("Failed to load daily quiz JSON");
    quizData = await quizResp.json();
    _syncSelectedExam();

    if (archResp && archResp.ok) {
      const archData = await archResp.json();
      const dateSel = document.getElementById("quizDateSelect");
      if (dateSel && Array.isArray(archData.archives) && archData.archives.length) {
        dateSel.innerHTML = "";
        archData.archives.forEach((item, idx) => {
          const opt = document.createElement("option");
          opt.value = idx === 0 ? "latest" : item.file;
          opt.textContent = idx === 0 ? `📅 ${item.display_date} (Latest)` : `🗂️ ${item.display_date} (Archive)`;
          dateSel.appendChild(opt);
        });
      }
    }

    const badge = document.getElementById("quizDateBadge");
    if (badge && quizData) {
      badge.textContent = `${selectedExamLabel} • ${quizData.display_date} • ${activeQuestions.length} MCQs`;
    }
    refreshHighScoreBanner();
  } catch (err) {
    console.error("[DailyQuiz] Error loading quiz:", err);
    const badge = document.getElementById("quizDateBadge");
    if (badge) badge.textContent = "Daily 50-MCQ Mock Test";
  }
});

function startDailyQuiz() {
  _syncSelectedExam();
  if (!quizData || !activeQuestions.length) {
    alert("Quiz questions are still loading. Please try again in a second.");
    return;
  }

  currentIdx = 0;
  userAnswers = new Array(activeQuestions.length).fill(null);
  timerSeconds = 0;
  lastResultSummary = null;

  document.getElementById("quizIntroBar").classList.add("hidden");
  document.getElementById("quizHeaderActions").classList.add("hidden");
  document.getElementById("quizResultScreen").classList.add("hidden");
  document.getElementById("quizReviewContainer").classList.add("hidden");
  document.getElementById("quizWorkspace").classList.remove("hidden");

  if (timerInterval) clearInterval(timerInterval);
  updateTimerDisplay();
  timerInterval = setInterval(() => {
    timerSeconds++;
    updateTimerDisplay();
  }, 1000);

  renderPalette();
  renderQuestion();
}

function updateTimerDisplay() {
  const mins = String(Math.floor(timerSeconds / 60)).padStart(2, "0");
  const secs = String(timerSeconds % 60).padStart(2, "0");
  const el = document.getElementById("quizTimerDisplay");
  if (el) el.textContent = `${mins}:${secs}`;
}

function renderPalette() {
  const grid = document.getElementById("quizPaletteGrid");
  if (!grid || !activeQuestions.length) return;
  grid.innerHTML = "";

  activeQuestions.forEach((q, idx) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = idx + 1;
    btn.onclick = () => {
      currentIdx = idx;
      renderQuestion();
    };
    const isAnswered = userAnswers[idx] !== null;
    const isCurrent = idx === currentIdx;
    btn.className = `h-7 rounded text-[11px] font-bold transition cursor-pointer ${
      isCurrent
        ? "ring-2 ring-blue-600 " + (isAnswered ? "bg-emerald-600 text-white" : "bg-blue-50 text-blue-800 border border-blue-400")
        : isAnswered
        ? "bg-emerald-500 text-white hover:bg-emerald-600"
        : "bg-white text-slate-700 border border-slate-300 hover:bg-slate-100"
    }`;
    grid.appendChild(btn);
  });
}

function renderQuestion() {
  const total = activeQuestions.length;
  const q = activeQuestions[currentIdx];

  document.getElementById("quizQuestionCounter").textContent = `Question ${currentIdx + 1} of ${total}`;
  document.getElementById("quizSubjectBadge").textContent = q.subject;
  document.getElementById("quizQuestionText").textContent = `${currentIdx + 1}. ${q.question}`;

  const attempted = userAnswers.filter((a) => a !== null).length;
  document.getElementById("quizAttemptedCount").textContent = `Attempted: ${attempted} / ${total}`;
  document.getElementById("quizProgressBar").style.width = `${Math.round(((currentIdx + 1) / total) * 100)}%`;

  const optsContainer = document.getElementById("quizOptionsContainer");
  optsContainer.innerHTML = "";
  const letters = ["A", "B", "C", "D"];

  q.options.forEach((optText, oIdx) => {
    const selected = userAnswers[currentIdx] === oIdx;
    const btn = document.createElement("button");
    btn.type = "button";
    btn.onclick = () => selectQuizOption(oIdx);
    btn.className = `w-full text-left p-3.5 rounded-xl border-2 transition flex items-center gap-3 cursor-pointer ${
      selected
        ? "border-emerald-600 bg-emerald-50 text-emerald-950 font-bold shadow-sm"
        : "border-slate-200 bg-white hover:border-emerald-300 hover:bg-slate-50 text-slate-800 font-medium"
    }`;
    btn.innerHTML = `
      <span class="w-7 h-7 rounded-lg flex items-center justify-center text-xs font-extrabold shrink-0 ${
        selected ? "bg-emerald-600 text-white" : "bg-slate-100 text-slate-700"
      }">${letters[oIdx]}</span>
      <span class="text-sm">${escapeHtml(optText)}</span>
    `;
    optsContainer.appendChild(btn);
  });

  document.getElementById("prevQBtn").disabled = currentIdx === 0;
  document.getElementById("prevQBtn").classList.toggle("opacity-40", currentIdx === 0);
  const nextBtn = document.getElementById("nextQBtn");
  if (currentIdx === total - 1) {
    nextBtn.innerHTML = `Finish &amp; Submit <i class="fas fa-check-circle ml-1"></i>`;
    nextBtn.onclick = submitDailyQuiz;
  } else {
    nextBtn.innerHTML = `Next <i class="fas fa-arrow-right ml-1"></i>`;
    nextBtn.onclick = nextQuizQuestion;
  }

  renderPalette();
}

function selectQuizOption(optIdx) {
  userAnswers[currentIdx] = optIdx;
  renderQuestion();
}

function clearCurrentAnswer() {
  userAnswers[currentIdx] = null;
  renderQuestion();
}

function prevQuizQuestion() {
  if (currentIdx > 0) {
    currentIdx--;
    renderQuestion();
  }
}

function nextQuizQuestion() {
  if (currentIdx < activeQuestions.length - 1) {
    currentIdx++;
    renderQuestion();
  }
}

function submitDailyQuiz() {
  if (timerInterval) {
    clearInterval(timerInterval);
    timerInterval = null;
  }

  const total = activeQuestions.length;
  let correct = 0;
  let wrong = 0;
  let skipped = 0;
  const subjectStats = {};

  activeQuestions.forEach((q, idx) => {
    if (!subjectStats[q.subject]) {
      subjectStats[q.subject] = { correct: 0, total: 0 };
    }
    subjectStats[q.subject].total++;

    const ans = userAnswers[idx];
    if (ans === null) {
      skipped++;
    } else if (ans === q.answer) {
      correct++;
      subjectStats[q.subject].correct++;
    } else {
      wrong++;
    }
  });

  const percent = Math.round((correct / total) * 100);
  const mins = String(Math.floor(timerSeconds / 60)).padStart(2, "0");
  const secs = String(timerSeconds % 60).padStart(2, "0");
  const timeStr = `${mins}:${secs}`;

  let gradeMsg = "Keep practicing daily to boost your score!";
  if (percent >= 80) gradeMsg = "Outstanding! Exam-ready performance!";
  else if (percent >= 60) gradeMsg = "Very Good! Keep up the consistent preparation.";
  else if (percent >= 40) gradeMsg = "Good start! Review the explanations below to improve.";

  lastResultSummary = {
    correct,
    total,
    percent,
    wrong,
    skipped,
    timeStr,
    date: quizData.display_date,
    subjectStats
  };

  document.getElementById("quizWorkspace").classList.add("hidden");
  document.getElementById("quizResultScreen").classList.remove("hidden");
  document.getElementById("quizHeaderActions").classList.remove("hidden");

  document.getElementById("resScore").textContent = `${correct} / ${total}`;
  document.getElementById("resPercent").textContent = `${percent}%`;
  document.getElementById("resWrongSkipped").textContent = `${wrong} / ${skipped}`;
  document.getElementById("resTimeTaken").textContent = timeStr;
  document.getElementById("resultPerformanceMsg").textContent = gradeMsg;

  const breakdownEl = document.getElementById("resSubjectBreakdown");
  breakdownEl.innerHTML = "";
  Object.entries(subjectStats).forEach(([subj, st]) => {
    const card = document.createElement("div");
    card.className = "bg-slate-50 border border-slate-200 rounded-xl p-3 text-center";
    card.innerHTML = `
      <span class="block text-[11px] font-bold text-slate-500 truncate">${escapeHtml(subj)}</span>
      <span class="text-base font-extrabold text-slate-900">${st.correct} / ${st.total}</span>
    `;
    breakdownEl.appendChild(card);
  });

  buildAnswerReview();
  const previewEl = document.getElementById("quizSharePreviewText");
  if (previewEl) {
    previewEl.textContent = _getShareText() + "\n👉 Join Today's Quiz: https://karmasangbad.github.io/#daily-quiz";
  }

  // Show High Score Name Popup if player beat or set the record
  document.getElementById("quizIntroBar").classList.remove("hidden");
  if (_isNewHighScore(correct, timerSeconds)) {
    const modal = document.getElementById("highScoreModal");
    const desc = document.getElementById("highScoreModalDesc");
    if (desc) {
      desc.textContent = currentHighScore
        ? `You beat ${currentHighScore.name}'s record (${currentHighScore.score}/${total}) with ${correct}/${total} (${percent}%)! Enter your name:`
        : `You set the first record of ${correct}/${total} (${percent}%)! Enter your name to display on the quiz section:`;
    }
    if (modal) modal.classList.remove("hidden");
  }
}

function buildAnswerReview() {
  const container = document.getElementById("quizReviewContainer");
  container.innerHTML = "";
  const letters = ["A", "B", "C", "D"];

  activeQuestions.forEach((q, idx) => {
    const uAns = userAnswers[idx];
    const isCorrect = uAns === q.answer;
    const isSkipped = uAns === null;

    const statusBadge = isSkipped
      ? `<span class="px-2 py-0.5 rounded bg-slate-200 text-slate-700 text-[11px] font-bold">Skipped</span>`
      : isCorrect
      ? `<span class="px-2 py-0.5 rounded bg-emerald-100 text-emerald-800 text-[11px] font-bold">Correct</span>`
      : `<span class="px-2 py-0.5 rounded bg-red-100 text-red-800 text-[11px] font-bold">Wrong</span>`;

    const card = document.createElement("div");
    card.className = `p-4 rounded-xl border ${isCorrect ? "border-emerald-200 bg-emerald-50/40" : isSkipped ? "border-slate-200 bg-slate-50" : "border-red-200 bg-red-50/30"}`;
    card.innerHTML = `
      <div class="flex items-center justify-between gap-2 mb-1.5">
        <span class="text-xs font-bold text-slate-500">Q${idx + 1} • ${escapeHtml(q.subject)}</span>
        ${statusBadge}
      </div>
      <p class="text-sm font-bold text-slate-900 mb-2">${escapeHtml(q.question)}</p>
      <div class="text-xs space-y-1">
        ${!isSkipped && !isCorrect ? `<p class="text-red-700">Your Answer: <b>${letters[uAns]}. ${escapeHtml(q.options[uAns])}</b></p>` : ""}
        <p class="text-emerald-800">Correct Answer: <b>${letters[q.answer]}. ${escapeHtml(q.options[q.answer])}</b></p>
        <p class="text-slate-600 mt-1"><i>Explanation:</i> ${escapeHtml(q.explanation || "")}</p>
      </div>
    `;
    container.appendChild(card);
  });
}

function toggleAnswerReview() {
  const el = document.getElementById("quizReviewContainer");
  el.classList.toggle("hidden");
}

function _getShareText() {
  if (!lastResultSummary) return "Try today's Daily 50-MCQ Govt Exam Mock Test on KarmaSangbad!";
  const r = lastResultSummary;
  const icons = {
    "Mathematics": "📐",
    "History": "🏛️",
    "Geography": "🌍",
    "GK & Polity": "⚖️",
    "General Science": "🔬"
  };

  let rankBadge = "💪 Keep Practicing!";
  if (r.percent >= 80) rankBadge = "🏆 Top Scorer! Exam Ready!";
  else if (r.percent >= 60) rankBadge = "🔥 Great Performance!";
  else if (r.percent >= 40) rankBadge = "👍 Good Effort!";

  const subjLines = Object.entries(r.subjectStats || {})
    .map(([subj, st]) => `${icons[subj] || "📌"} ${subj}: ${st.correct}/${st.total}`)
    .join("\n");

  return `🎯 My Daily 50-MCQ Govt Exam Quiz Result (${r.date})
📌 Exam Syllabus: ${selectedExamLabel}
${rankBadge}

✅ Total Score: ${r.correct}/${r.total} (${r.percent}%)
❌ Wrong: ${r.wrong} | ⏭️ Skipped: ${r.skipped}
⏱️ Time Taken: ${r.timeStr}

📊 Subject-Wise Marks:
${subjLines}

🚀 Preparing for PSC, Railway, Police or SSC? Join today's free 50-MCQ Mock Test & see if you can beat my score!`;
}

function shareQuizOnFacebook() {
  const fullPost = `${_getShareText()}\n\n👉 Take Today's Quiz: https://karmasangbad.github.io/#daily-quiz`;
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(fullPost).catch(() => {});
  }
  const url = encodeURIComponent("https://karmasangbad.github.io/#daily-quiz");
  const quote = encodeURIComponent(_getShareText());
  window.open(`https://www.facebook.com/sharer/sharer.php?u=${url}&quote=${quote}`, "_blank", "noopener,noreferrer");
}

function shareQuizOnWhatsApp() {
  const msg = encodeURIComponent(`${_getShareText()} https://karmasangbad.github.io/#daily-quiz`);
  window.open(`https://api.whatsapp.com/send?text=${msg}`, "_blank", "noopener,noreferrer");
}

function copyQuizResult() {
  const text = `${_getShareText()} https://karmasangbad.github.io/#daily-quiz`;
  navigator.clipboard.writeText(text).then(() => {
    const lbl = document.getElementById("copyBtnText");
    if (lbl) {
      lbl.textContent = "Copied!";
      setTimeout(() => (lbl.textContent = "Copy Result"), 2000);
    }
  });
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}
