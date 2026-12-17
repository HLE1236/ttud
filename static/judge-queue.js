const pendingJobs = new Map();
const sendingJobs = new Map();
const processedJobs = new Set();
let pollingJobs = false;
let jobsLoaded = false;

function examSession(exam) {
  return exam ? exam.examId + ":" + exam.startTimeMs : "";
}

function pendingFor(pid) {
  return sendingJobs.has(pid) || [...pendingJobs.values()].some(job => job.pid === pid);
}

function updateSubmitButton() {
  const button = document.getElementById("btn-submit");
  const waiting = pendingFor(state.currentProblem?.id);
  button.disabled = waiting || Boolean(state.activeExam?.closing);
  button.innerHTML = waiting ? "Đang chấm..." : 'Nộp bài <kbd>Ctrl+⇧+↵</kbd>';
}

function showJudgeNotice(pid, message, result) {
  const notice = document.createElement("div");
  notice.className = "surface judge-notice";
  const title = getProblemMap()[pid]?.title || pid;
  notice.innerHTML = '<span></span><button class="btn-link">Xem kết quả</button><button class="btn-link" aria-label="Đóng">✕</button>';
  notice.querySelector("span").textContent = title + " · " + message;
  const [open, close] = notice.querySelectorAll("button");
  open.hidden = !result;
  open.onclick = async () => {
    if (state.currentProblem?.id !== pid || !document.getElementById("prob-statement").innerHTML) await openProblem(pid, !state.activeExam && Boolean(practiceProgress[pid]));
    else switchView("arena");
    if (state.currentProblem?.id !== pid) return;
    renderVerdictResult(result);
    setRightTab("verdict");
    notice.remove();
  };
  close.onclick = () => notice.remove();
  document.getElementById("judge-notices").prepend(notice);
}

async function submitSolution() {
  const prob = state.currentProblem;
  const exam = state.activeExam;
  if (!prob || prob.judge_available === false || pendingFor(prob.id)) return;
  if (exam && (exam.closing || exam.isPaused || Date.now() >= exam.endTimeMs || !exam.problemIds.includes(prob.id))) {
    showJudgeNotice(prob.id, "Chỉ được nộp câu trong đề khi đồng hồ đang chạy.");
    return;
  }
  const pid = prob.id;
  const session = examSession(exam);
  if (trainingPid === pid && !exam) {
    const item = practiceProgress[pid];
    item.submitted = item.hint ? "hint" : "solo";
    savePractice();
  }
  sendingJobs.set(pid, session);
  updateSubmitButton();
  setRightTab("verdict");
  document.getElementById("verdict-container").textContent = "Đang chấm...";
  try {
    const response = await apiPost("/api/submit", {
      async: true, problem_id: pid, code: state.editor.getValue(),
      session, deadline: exam?.endTimeMs,
    });
    if (!response.id) {
      if (!session) recordPracticeResult(pid, "error");
      throw new Error(response.error || "Không nhận được mã bài nộp");
    }
    if (!processedJobs.has(response.id)) pendingJobs.set(response.id, {pid, session});
  } catch (err) {
    jobsLoaded = false;
    if (state.currentProblem?.id === pid) document.getElementById("verdict-container").textContent = err.message;
    showJudgeNotice(pid, err.message);
  } finally {
    sendingJobs.delete(pid);
    updateSubmitButton();
    pollJobs();
  }
}

async function publishJob(job) {
  const {pid, result, session, id} = job;
  if (job.error) {
    if (!session) recordPracticeResult(pid, "error");
    showJudgeNotice(pid, job.error);
    if (state.currentProblem?.id === pid) document.getElementById("verdict-container").textContent = job.error;
    return;
  }
  const exam = state.activeExam;
  if (session && session === examSession(exam)) {
    exam.appliedJobs ||= [];
    if (!exam.appliedJobs.includes(id)) {
      exam.appliedJobs.push(id);
      onExamProblemSubmitted(pid, result);
    }
  }
  const problem = getProblemMap()[pid];
  if (problem) problem.status = result.problem_status;
  if (result.mistake) state.bootstrap.mistakes[pid] = result.mistake;
  state.bootstrap.stats = result.stats;
  if (!session) {
    recordPracticeResult(pid, result.verdict);
    await practiceSave;
  }
  updateTopStats();
  renderRoadmap();
  renderProblemBankFilters();
  renderProblemTable();
  if (state.currentProblem?.id === pid && document.getElementById("prob-statement").innerHTML) {
    renderVerdictResult(result);
    drawGuideLadder();
    const full = await apiGet("/api/problem/" + encodeURIComponent(pid));
    if (state.currentProblem?.id === pid) renderHistory(full.submissions);
  }
  showJudgeNotice(pid, result.verdict, result);
}

async function pollJobs() {
  if (pollingJobs || !state.bootstrap) return;
  pollingJobs = true;
  try {
    const previous = new Set(pendingJobs.keys());
    const jobs = await apiGet("/api/jobs");
    const liveIds = new Set(jobs.map(job => job.id));
    for (const id of previous) {
      if (!liveIds.has(id)) pendingJobs.delete(id);
    }
    jobsLoaded = true;
    for (const job of jobs) {
      pendingJobs.set(job.id, job);
      if (!job.result && !job.error) continue;
      if (!processedJobs.has(job.id)) {
        await publishJob(job);
        processedJobs.add(job.id);
      }
      await apiPost("/api/jobs/ack", {id: job.id});
      pendingJobs.delete(job.id);
    }
    updateSubmitButton();
    if (state.activeExam?.closing) finishExam(state.activeExam.timedOut);
  } catch (error) {
    jobsLoaded = false;
    console.warn("Chưa đồng bộ được bài nộp", error);
  } finally {
    pollingJobs = false;
  }
}

function waitForExamJobs(exam, timedOut) {
  const session = examSession(exam);
  if (!exam.closing) {
    exam.closing = true;
    exam.timedOut = timedOut;
    exam.closedAt = exam.pausedAtMs || Date.now();
    saveActiveExam();
    clearInterval(state.examTimerInterval);
    updateSubmitButton();
    jobsLoaded = false;
    pollJobs();
  }
  const waiting = !jobsLoaded || [...sendingJobs.values()].includes(session)
    || [...pendingJobs.values()].some(job => job.session === session);
  document.getElementById("judge-finishing").hidden = !waiting;
  return waiting;
}

function initJudgeSettings() {
  const dialog = document.getElementById("judge-settings");
  const form = dialog.querySelector("form");
  for (const [key, label] of [["practice_delay_sec", "Luyện tập"], ["exam_delay_sec", "Thi thử"]]) {
    const group = document.createElement("fieldset");
    group.innerHTML = '<legend>' + label + '</legend><div class="delay-inputs">' +
      '<input type="range" min="0" max="300" aria-label="' + label + '">' +
      '<input class="select-input" type="number" required min="0" max="300" name="' + key +
      '" aria-label="' + label + ' (giây)"> giây</div>';
    const [slider, number] = group.querySelectorAll("input");
    slider.oninput = () => number.value = slider.value;
    number.oninput = () => slider.value = number.value;
    for (const n of [0, 5, 10, 30, 60]) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "btn btn-sm btn-ghost";
      button.textContent = n + "s";
      button.onclick = () => number.value = slider.value = n;
      group.append(button);
    }
    form.querySelector(".delay-fields").append(group);
  }
  const reset = defaults => {
    for (const input of form.querySelectorAll("[name]")) {
      input.value = defaults ? 0 : state.bootstrap.settings[input.name] || 0;
      input.oninput();
    }
    form.querySelector("output").textContent = "";
  };
  document.getElementById("judge-config").onclick = () => { reset(false); dialog.showModal(); };
  form.querySelector(".reset-delay").onclick = () => reset(true);
  form.querySelector(".cancel-delay").onclick = () => dialog.close();
  form.onsubmit = async event => {
    event.preventDefault();
    try {
      const values = Object.fromEntries(new FormData(form));
      const response = await apiPost("/api/judge-settings", values);
      if (!response.ok) throw new Error(response.error);
      Object.assign(state.bootstrap.settings, values);
      dialog.close();
    } catch (err) {
      form.querySelector("output").textContent = "Chưa lưu được. " + err.message;
    }
  };
}
