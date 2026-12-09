const TOPIC_LABELS = {
  "stl-basic": "Mảng, STL & Xử lý chuỗi / Log",
  "prefix-sum": "Mảng cộng dồn 1D/2D & Cấu trúc đoạn (RMQ, SegTree)",
  "two-pointers": "Hai con trỏ & Cửa sổ trượt (Sliding Window)",
  "greedy": "Tham lam (Greedy)",
  "divide-conquer": "Chia để trị & Chặt nhị phân kết quả",
  "backtrack-gen": "Quay lui: Sinh cấu hình, Tập con & Tổ hợp",
  "branch-bound": "Nhánh và cận: Phân công, Chia nhóm & Hành trình",
  "dp-1d": "QHĐ Tuyến tính 1 chiều (Cầu thang, Không kề)",
  "dp-knapsack": "QHĐ Ba lô (Knapsack), Đổi tiền & Chứng khoán",
  "dp-subseq": "QHĐ Dãy con & Xâu (LIS, LCS, Đối xứng)",
  "dp-grid": "QHĐ Lưới 2D/3D & Bitmask trên bảng",
  "graph-traversal": "Đồ thị: BFS, DFS, Cây & Tarjan (Khớp/Cầu/SCC)",
  "graph-shortest-mst": "Đồ thị: Đường đi ngắn nhất (Dijkstra) & Cây khung (MST)",
  "graph-advanced": "Đồ thị nâng cao: Luồng, Cặp ghép & Bitmask DP"
};

const STARTER_CPP = `#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    // Viết code C++ của bạn tại đây
    

    return 0;
}
`;

const state = {
  bootstrap: null,
  currentView: "roadmap",
  roadmapMode: "practice8",
  roadmapTrack: "all",
  activeTheoryTab: "mindset",
  activeHandbookTab: "overview",
  currentProblem: null,
  editor: null,
  fontSize: 14,
  theme: "dark",
  draftTimer: null,
  noteTimer: null,
  busyJudge: false,
  examFilterTrack: "midterm",
  examRandomLevel: "standard",
  examArchetype: "standard_2025",
  examCustomEloMin: 1100,
  examCustomEloMax: 1400,
  examAvoidSolved: true,
  examAvoidRecent: true,
  vtSearchQuery: "",
  activeExam: null,
  lastFinishedExam: null,
  examTimerInterval: null,
};

function esc(str) {
  if (str == null) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function convertLegacyMathExpr(inner) {
  return String(inner)
    .replace(/\\text\{([^{}]*)\}/g, "$1")
    .replace(/\\binom\{([^{}]*)\}\{([^{}]*)\}/g, "C($1, $2)")
    .replace(/\\le(?![a-zA-Z])/g, "≤")
    .replace(/\\ge(?![a-zA-Z])/g, "≥")
    .replace(/\\times(?![a-zA-Z])/g, "×")
    .replace(/\\cdot(?![a-zA-Z])/g, "·")
    .replace(/\\to(?![a-zA-Z])/g, "→")
    .replace(/\\implies(?![a-zA-Z])/g, "⇒")
    .replace(/\\approx(?![a-zA-Z])/g, "≈")
    .replace(/\\dots(?![a-zA-Z])/g, "...")
    .replace(/\\min(?![a-zA-Z])/g, "min")
    .replace(/\\max(?![a-zA-Z])/g, "max")
    .replace(/\\log(?![a-zA-Z])/g, "log")
    .replace(/\{([^{}]+)\}/g, "$1")
    .trim();
}

function renderProse(text) {
  if (!text) return "";
  const lines = String(text).replace(/\r\n/g, "\n").split("\n");
  let html = "";
  let inList = false;
  const fmtInline = (s) => fmtInlineRich(s, null, { convertLegacyMath: true });

  for (const raw of lines) {
    const t = raw.trim();
    if (t.startsWith("- ")) {
      if (!inList) {
        html += "<ul>";
        inList = true;
      }
      html += `<li>${fmtInline(t.slice(2))}</li>`;
    } else {
      if (inList) {
        html += "</ul>";
        inList = false;
      }
      if (t !== "") {
        html += `<p>${fmtInline(raw)}</p>`;
      }
    }
  }
  if (inList) html += "</ul>";
  return html;
}

async function apiGet(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

async function apiPost(url, payload) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return res.json();
}

function switchView(view) {
  state.currentView = view;
  document.querySelectorAll(".nav-tab").forEach((b) => {
    b.classList.toggle("active", b.dataset.view === view);
  });
  document.querySelectorAll(".view").forEach((v) => {
    v.classList.toggle("active", v.id === `view-${view}`);
  });
  if (view === "arena" && state.editor) {
    setTimeout(() => state.editor.refresh(), 25);
  }
  if (view === "exam" && typeof renderExamView === "function") {
    renderExamView();
  }
  if (view === "visualizer" && typeof renderVisualizerView === "function") {
    renderVisualizerView();
  }
}

window.openVisualizer = function (tab) {
  switchView("visualizer");
  if (typeof renderVisualizerView === "function") {
    renderVisualizerView(tab);
  }
};

function getProblemMap() {
  const m = {};
  (state.bootstrap?.problems || []).forEach((p) => {
    m[p.id] = p;
  });
  return m;
}

function diffBadgeClass(diff) {
  if (diff === "Cơ bản" || diff === "Dễ") return "badge-easy";
  if (diff === "Trung bình") return "badge-medium";
  return "badge-hard";
}

function getExamTargetDateStr() {
  return state.bootstrap?.settings?.exam_target_date || state.bootstrap?.roadmap?.target_date || "2026-11-29";
}

window.editExamTargetDate = async function () {
  const cur = getExamTargetDateStr();
  const inp = prompt("Nhập ngày thi Giữa kỳ mới (định dạng YYYY-MM-DD, ví dụ 2026-12-06):", cur);
  if (!inp) return;
  const trimmed = inp.trim();
  if (!/^\d{4}-\d{2}-\d{2}$/.test(trimmed)) {
    alert("Định dạng ngày chưa hợp lệ. Hãy nhập dạng YYYY-MM-DD (ví dụ 2026-12-06).");
    return;
  }
  if (!state.bootstrap.settings) state.bootstrap.settings = {};
  state.bootstrap.settings.exam_target_date = trimmed;
  await apiPost("/api/settings", { key: "exam_target_date", value: trimmed });
  updateTopStats();
};

function updateTopStats() {
  const s = state.bootstrap.stats;
  document.getElementById("nav-total-count").textContent = state.bootstrap.problems.length;
  document.getElementById("top-ac-progress").textContent = `${s.solved}/${s.total}`;

  const dateStr = getExamTargetDateStr();
  const [yy, mm, dd] = dateStr.split("-").map(Number);
  const now = new Date();
  const target = new Date(yy || 2026, (mm || 11) - 1, dd || 29);
  const diffDays = Math.ceil((target - new Date(now.getFullYear(), now.getMonth(), now.getDate())) / 86400000);
  const shortLabel = `${String(dd || 29).padStart(2, "0")}/${String(mm || 11).padStart(2, "0")}`;
  const cd = document.getElementById("countdown-badge");
  if (cd) {
    cd.textContent = diffDays > 0 ? `Còn ${diffDays} ngày · Thi ${shortLabel} ✎` : `Mốc thi: ${shortLabel} ✎`;
    cd.onclick = window.editExamTargetDate;
  }
}

const SUN_SVG = '<svg class="ui-ico" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>';
const MOON_SVG = '<svg class="ui-ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>';

function applyTheme(theme) {
  state.theme = theme;
  document.documentElement.setAttribute("data-theme", theme);
  document.getElementById("theme-toggle").innerHTML = theme === "dark" ? SUN_SVG : MOON_SVG;
  if (state.editor) {
    state.editor.setOption("theme", theme === "dark" ? "dracula" : "default");
  }
}

function getPracticeCheckedMap() {
  try {
    return JSON.parse(state.bootstrap?.settings?.practice_checked || "{}");
  } catch (e) {
    return {};
  }
}

window.togglePracticeDayDone = async function (day, checked) {
  const cur = getPracticeCheckedMap();
  cur[String(day)] = checked ? 1 : 0;
  const val = JSON.stringify(cur);
  if (!state.bootstrap.settings) state.bootstrap.settings = {};
  state.bootstrap.settings.practice_checked = val;
  await apiPost("/api/settings", { key: "practice_checked", value: val });
  renderRoadmap();
};

function renderPractice8Days() {
  const plan = state.bootstrap?.practice_8days;
  if (!plan || !Array.isArray(plan.days)) return false;
  const pmap = getProblemMap();
  const checkedMap = getPracticeCheckedMap();
  const checkedDays = plan.days.filter((d) => checkedMap[String(d.day)]).length;
  const ids = [...new Set(plan.days.flatMap((d) => d.problems || []))];
  const solved = ids.filter((pid) => pmap[pid]?.status?.solved).length;
  const pct = ids.length ? Math.round((solved * 100) / ids.length) : 0;
  const pctDays = plan.days.length ? Math.round((checkedDays * 100) / plan.days.length) : 0;

  document.getElementById("roadmap-summary").innerHTML = `
    <div class="sum-box">
      <div class="sum-box-label">Bài đã AC</div>
      <div class="sum-box-val">${solved} / ${ids.length} bài (${pct}%)</div>
      <div class="progress-bar"><div class="progress-fill" style="width:${pct}%"></div></div>
    </div>
    <div class="sum-box">
      <div class="sum-box-label">Ngày đã hoàn thành</div>
      <div class="sum-box-val">${checkedDays} / ${plan.days.length} ngày</div>
      <div class="progress-bar"><div class="progress-fill" style="width:${pctDays}%"></div></div>
    </div>
  `;

  document.getElementById("roadmap-days").innerHTML = plan.days
    .map((d) => {
      const done = Boolean(checkedMap[String(d.day)]);
      const probs = d.problems || [];
      const acInDay = probs.filter((pid) => pmap[pid]?.status?.solved).length;
      const theoryBtns = (d.theory_chapters || [])
        .map((cid) => `<button class="btn-link small" onclick="openTheoryChapter('${cid}')">Lý thuyết ${cid.replace("chap", "Chương ")}</button>`)
        .join(" · ");
      const vizBtn = d.visualizer_hint
        ? ` · <button class="btn-link small" onclick="openVisualizer('${d.visualizer_hint}')">Visualizer</button>`
        : "";
      const probItems = probs
        .map((pid) => {
          const p = pmap[pid];
          if (!p) return "";
          const ok = Boolean(p.status?.solved);
          const tried = !ok && (p.status?.attempts || 0) > 0;
          const dotCls = ok ? "ac" : tried ? "tried" : "";
          const vBadge = ok
            ? `<span class="badge verdict-AC">AC</span>`
            : tried
            ? `<span class="badge verdict-WA">${esc(p.status.last_verdict)}</span>`
            : `<span class="badge ${diffBadgeClass(p.difficulty)}">${esc(p.difficulty)}</span>`;
          return `
            <div class="day-prob-item" onclick="openProblem('${pid}')">
              <div class="day-prob-left">
                <span class="status-dot ${dotCls}"></span>
                <span class="day-prob-title">${esc(p.title)}</span>
              </div>
              <div style="display:flex;gap:6px;align-items:center;">
                <span class="muted small">${p.exam_tags?.length ? esc(p.exam_tags[0]) : ""}</span>
                ${vBadge}
              </div>
            </div>`;
        })
        .join("");
      return `
        <div class="surface day-card track-midterm ${done ? "day-done" : ""}">
          <div class="day-top-section">
            <div class="day-head">
              <div>
                <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
                  <span class="badge badge-midterm">Ngày ${d.day}</span>
                  <span class="muted small">AC ${acInDay}/${probs.length}</span>
                </div>
                <div class="day-title">${esc(d.title)}</div>
              </div>
              <label class="day-check-label">
                <input type="checkbox" ${done ? "checked" : ""} onchange="togglePracticeDayDone(${d.day}, this.checked)" />
                Hoàn thành
              </label>
            </div>
            <div class="day-theory-row">${theoryBtns}${vizBtn}</div>
          </div>
          <div class="day-problems">${probItems}</div>
        </div>`;
    })
    .join("");
  return true;
}

function renderRoadmap() {
  const trackFilter = document.getElementById("roadmap-track-filter");
  if (state.roadmapMode === "practice8" && state.bootstrap?.practice_8days?.days?.length) {
    if (trackFilter) trackFilter.style.display = "none";
    if (renderPractice8Days()) return;
  }
  if (trackFilter) trackFilter.style.display = "";

  const { roadmap, stats, roadmap_checked } = state.bootstrap;
  const pmap = getProblemMap();
  const checkedDays = roadmap.days.filter((d) => roadmap_checked?.[String(d.day)]).length;
  const coreIds = [...new Set(roadmap.days.flatMap((d) => d.problems || []))];
  const coreSolved = coreIds.filter((pid) => pmap[pid]?.status?.solved).length;
  const btDpIds = [...new Set(roadmap.days.filter((d) => d.phase === "backtracking" || d.phase === "dp").flatMap((d) => d.problems || []))];
  const btDpSolved = btDpIds.filter((pid) => pmap[pid]?.status?.solved).length;
  const pctAll = stats.total ? Math.round((stats.solved * 100) / stats.total) : 0;
  const pctCore = coreIds.length ? Math.round((coreSolved * 100) / coreIds.length) : 0;
  const pctBtDp = btDpIds.length ? Math.round((btDpSolved * 100) / btDpIds.length) : 0;

  document.getElementById("roadmap-summary").innerHTML = `
    <div class="sum-box">
      <div class="sum-box-label">Bài trọng tâm Lộ trình</div>
      <div class="sum-box-val">${coreSolved} / ${coreIds.length} bài (${pctCore}%)</div>
      <div class="progress-bar"><div class="progress-fill" style="width:${pctCore}%"></div></div>
    </div>
    <div class="sum-box">
      <div class="sum-box-label">Quay lui &amp; QHĐ (Chặng 6–11)</div>
      <div class="sum-box-val">${btDpSolved} / ${btDpIds.length} bài (${pctBtDp}%)</div>
      <div class="progress-bar"><div class="progress-fill" style="width:${pctBtDp}%"></div></div>
    </div>
    <div class="sum-box">
      <div class="sum-box-label">Tổng tiến độ kho đề</div>
      <div class="sum-box-val">${stats.solved} / ${stats.total} bài (${pctAll}%)</div>
      <div class="progress-bar"><div class="progress-fill" style="width:${pctAll}%"></div></div>
    </div>
    <div class="sum-box">
      <div class="sum-box-label">Số chặng đã hoàn thành</div>
      <div class="sum-box-val">${checkedDays} / ${roadmap.days.length} chặng</div>
      <div class="progress-bar"><div class="progress-fill" style="width:${roadmap.days.length ? Math.round((checkedDays * 100) / roadmap.days.length) : 0}%"></div></div>
    </div>
  `;

  const container = document.getElementById("roadmap-days");
  const filteredDays = roadmap.days.filter(
    (d) => state.roadmapTrack === "all" || d.phase === state.roadmapTrack || d.track === state.roadmapTrack
  );

  container.innerHTML = filteredDays
    .map((d) => {
      const done = Boolean(roadmap_checked[String(d.day)]);
      const acInDay = d.problems.filter((pid) => pmap[pid]?.status?.solved).length;
      const trackBadge =
        d.track === "midterm"
          ? `<span class="badge badge-midterm">Giữa kỳ</span>`
          : `<span class="badge badge-final">Cuối kỳ</span>`;

      const theoryBtns = (d.theory_chapters || [])
        .map((cid) => `<button class="btn-link small" onclick="openTheoryChapter('${cid}')">Lý thuyết ${cid.replace("chap", "Chương ")}</button>`)
        .join(" · ");

      const renderDayProb = (pid) => {
        const p = pmap[pid];
        if (!p) return "";
        const solved = Boolean(p.status?.solved);
        const tried = !solved && (p.status?.attempts || 0) > 0;
        const dotCls = solved ? "ac" : tried ? "tried" : "";
        const vBadge = solved
          ? `<span class="badge verdict-AC">AC</span>`
          : tried
          ? `<span class="badge verdict-WA">${esc(p.status.last_verdict)}</span>`
          : `<span class="badge ${diffBadgeClass(p.difficulty)}">${esc(p.difficulty)}</span>`;
        const eloBadge = p.elo ? `<span class="badge badge-elo">Elo ${p.elo}</span>` : "";
        return `
          <div class="day-prob-item" onclick="openProblem('${pid}')">
            <div class="day-prob-left">
              <span class="status-dot ${dotCls}"></span>
              <span class="day-prob-title">${esc(p.title)}</span>
            </div>
            <div style="display:flex;gap:6px;align-items:center;">
              <span class="muted small">${p.exam_tags.length ? esc(p.exam_tags[0]) : ""}</span>
              ${eloBadge}
              ${vBadge}
            </div>
          </div>
        `;
      };

      const probItems = d.problems.map(renderDayProb).join("");
      const extraIds = d.extra_hustack || [];
      const extraAc = extraIds.filter((pid) => pmap[pid]?.status?.solved).length;
      const extraHtml = extraIds.length
        ? `
          <details class="day-extra-hustack">
            <summary>Luyện thêm HUSTack 2025.2 (${extraIds.length} bài · Đạt ${extraAc}/${extraIds.length})</summary>
            <div class="day-problems">${extraIds.map(renderDayProb).join("")}</div>
          </details>
        `
        : "";

      return `
        <div class="surface day-card track-${d.track} ${done ? "day-done" : ""}">
          <div class="day-top-section">
            <div class="day-head">
              <div>
                <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
                  ${trackBadge}
                  <span class="muted small">${esc(d.date)} · AC ${acInDay}/${d.problems.length}</span>
                </div>
                <div class="day-title">${esc(d.title)}</div>
              </div>
              <label class="day-check-label">
                <input type="checkbox" ${done ? "checked" : ""} onchange="toggleDayDone(${d.day}, this.checked)" />
                Hoàn thành
              </label>
            </div>
            <div class="day-goal">${renderProse(d.goal)}</div>
            <div class="day-theory-row">${theoryBtns}</div>
          </div>
          <div class="day-problems">${probItems}</div>
          ${extraHtml}
        </div>
      `;
    })
    .join("");
}

window.toggleDayDone = async function (day, checked) {
  await apiPost("/api/roadmap/toggle", { day, checked });
  state.bootstrap.roadmap_checked[String(day)] = checked ? 1 : 0;
  renderRoadmap();
};

function renderTheorySidebar() {
  const nav = document.getElementById("theory-chapters-nav");
  nav.innerHTML = state.bootstrap.theory.chapters
    .map(
      (c) =>
        `<button class="theory-nav-item ${state.activeTheoryTab === c.id ? "active" : ""}" data-chapter="${c.id}">
          Chương ${esc(c.number)}: ${esc(c.title)}
        </button>`
    )
    .join("");

  document.querySelectorAll(".theory-nav-item").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.chapter === state.activeTheoryTab);
    btn.onclick = () => {
      state.activeTheoryTab = btn.dataset.chapter;
      renderTheorySidebar();
      renderTheoryContent();
    };
  });
}

function renderTheoryContent() {
  const theory = state.bootstrap.theory;
  const pmap = getProblemMap();
  const box = document.getElementById("theory-content");

  if (state.activeTheoryTab === "mindset") {
    const mf = theory.mindset_framework;
    box.innerHTML = `
      <div class="theory-doc-inner">
        <h2>${esc(mf.title)}</h2>
        <p class="muted prose-lead">${esc(mf.subtitle)}</p>
      </div>
      <div class="step-grid">
        ${mf.steps
          .map(
            (s) => `
          <div class="step-card">
            <h4>${esc(s.name)}</h4>
            <div>${renderProse(s.detail)}</div>
            <div class="callout callout-tip small" style="margin-bottom:0;"><strong>Lưu ý:</strong> ${esc(s.tip)}</div>
          </div>`
          )
          .join("")}
      </div>
    `;
    return;
  }

  if (state.activeTheoryTab === "path") {
    box.innerHTML = renderLearningPath(theory, pmap);
    return;
  }

  if (state.activeTheoryTab === "cheatsheet") {
    if (theory.recognition) {
      box.innerHTML = renderRecognition(theory, pmap);
      return;
    }
    box.innerHTML = `
      <div class="theory-doc-inner">
        <h2>Đối chiếu giới hạn kích thước dữ liệu và Thuật toán</h2>
        <p class="muted prose-lead">Xác định lớp độ phức tạp khả thi từ giới hạn kích thước đầu vào <code>n</code>:</p>
      </div>
      <table class="theory-table">
        <thead>
          <tr><th>Dấu hiệu đề bài / Giới hạn</th><th>Thuật toán tương ứng</th><th>Độ phức tạp</th><th>Bài tập luyện</th></tr>
        </thead>
        <tbody>
          ${theory.pattern_cheatsheet
            .map(
              (r) => `
            <tr>
              <td><strong>${esc(r.signal)}</strong><div class="muted small">${esc(r.why)}</div></td>
              <td><span class="badge badge-midterm">${esc(r.algorithm)}</span></td>
              <td><code>${esc(r.complexity)}</code></td>
              <td>${(r.examples || [])
                .map((pid) =>
                  pmap[pid]
                    ? `<div><button class="btn-link small" onclick="openProblem('${pid}')">${esc(pmap[pid].title)}</button></div>`
                    : ""
                )
                .join("")}</td>
            </tr>`
            )
            .join("")}
        </tbody>
      </table>
    `;
    return;
  }

  if (state.activeTheoryTab === "vt_cheatsheet") {
    box.innerHTML = renderVtCheatsheet(theory, pmap);
    return;
  }

  if (state.activeTheoryTab === "handbook") {
    box.innerHTML = renderExamHandbook(theory, pmap);
    return;
  }

  const chap = theory.chapters.find((c) => c.id === state.activeTheoryTab) || theory.chapters[0];
  if (chap.lesson) {
    box.innerHTML = renderLessonChapter(chap, pmap);
    return;
  }
  const lecLinks = (chap.source_lectures || [])
    .map((l) => `<a class="btn btn-sm btn-ghost" href="/api/lecture/${encodeURIComponent(l)}.pdf" target="_blank">${esc(l)}.pdf</a>`)
    .join(" ");

  box.innerHTML = `
    <div class="theory-doc-inner">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;margin-bottom:12px;">
        <div>
          <span class="badge ${chap.track === "midterm" ? "badge-midterm" : "badge-final"}">${esc(chap.track === "midterm" ? "Giữa kỳ" : "Cuối kỳ")}</span>
          <h2 style="margin-top:6px;">Chương ${esc(chap.number)}: ${esc(chap.title)}</h2>
        </div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;">${lecLinks}</div>
      </div>
      <div>${renderProse(chap.summary)}</div>

      <div class="callout callout-tip">
        <h4>Bản chất thuật toán</h4>
        ${renderProse(chap.beginner_intuition)}
      </div>

      <div class="section-block">
        <h4>Quy trình phân tích</h4>
        <ol>
          ${(chap.how_to_think || []).map((t) => `<li style="margin-bottom:6px;">${renderProse(t)}</li>`).join("")}
        </ol>
      </div>

      <div class="section-block">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
          <h4 style="margin:0;">Mã nguồn C++17 mẫu</h4>
          <button class="btn btn-sm btn-ghost" onclick="copyChapterCode('${chap.id}', this)">Sao chép</button>
        </div>
        <pre class="code-box" id="chap-code-${chap.id}">${esc(chap.template_cpp)}</pre>
      </div>

      <div class="callout callout-warn">
        <h4>Lỗi cài đặt thường gặp (WA / TLE)</h4>
        <ul>${(chap.common_mistakes || []).map((m) => `<li>${esc(m)}</li>`).join("")}</ul>
      </div>

      <div class="section-block">
        <h4>Bài tập thực hành (${(chap.problems || []).length} bài)</h4>
        <div class="day-problems" style="border:1px solid var(--border);border-radius:var(--radius-sm);overflow:hidden;">
          ${(chap.problems || [])
            .map((pid) => {
              const p = pmap[pid];
              if (!p) return "";
              const solved = Boolean(p.status?.solved);
              return `
                <div class="day-prob-item" onclick="openProblem('${pid}')">
                  <div class="day-prob-left">
                    <span class="status-dot ${solved ? "ac" : ""}"></span>
                    <span class="day-prob-title">${esc(p.title)}</span>
                  </div>
                  <div style="display:flex;gap:6px;align-items:center;">
                    <span class="badge ${diffBadgeClass(p.difficulty)}">${esc(p.difficulty)}</span>
                    ${solved ? `<span class="badge verdict-AC">AC</span>` : `<span class="btn btn-sm btn-ghost">Mở bài</span>`}
                  </div>
                </div>`;
            })
            .join("")}
        </div>
      </div>
    </div>
  `;
}

window.copyChapterCode = function (cid, btn) {
  const el = document.getElementById(`chap-code-${cid}`);
  if (el) {
    navigator.clipboard?.writeText(el.textContent);
    if (btn) {
      btn.textContent = "Đã chép";
      setTimeout(() => { btn.textContent = "Sao chép"; }, 1400);
    }
  }
};

window.openTheoryChapter = function (cid, patternId) {
  state.activeTheoryTab = cid;
  switchView("theory");
  renderTheorySidebar();
  renderTheoryContent();
  if (patternId) {
    setTimeout(() => document.getElementById(`pat-${cid}-${patternId}`)?.scrollIntoView({ behavior: "smooth", block: "start" }), 50);
  } else {
    document.getElementById("theory-content")?.scrollTo?.(0, 0);
  }
};

window.scrollToPattern = function (anchorId) {
  document.getElementById(anchorId)?.scrollIntoView({ behavior: "smooth", block: "start" });
};

function probListHtml(pids, pmap, opts = {}) {
  const items = (pids || [])
    .map((pid, i) => {
      const p = pmap[pid];
      if (!p) return "";
      const solved = Boolean(p.status?.solved);
      const tried = !solved && (p.status?.attempts || 0) > 0;
      return `
        <div class="day-prob-item" onclick="openProblem('${pid}')">
          <div class="day-prob-left">
            <span class="status-dot ${solved ? "ac" : tried ? "tried" : ""}"></span>
            ${opts.numbered ? `<span class="muted small">${i + 1}.</span>` : ""}
            <span class="day-prob-title">${esc(p.title)}</span>
          </div>
          <div style="display:flex;gap:6px;align-items:center;">
            ${p.has_guide ? `<span class="badge badge-official" title="Có hướng dẫn từng tầng + khung code">Có hướng dẫn</span>` : ""}
            ${p.exam_tags?.length ? `<span class="muted small">${esc(p.exam_tags[0])}</span>` : ""}
            ${solved ? `<span class="badge verdict-AC">AC</span>` : `<span class="badge ${diffBadgeClass(p.difficulty)}">${esc(p.difficulty)}</span>`}
          </div>
        </div>`;
    })
    .join("");
  return items
    ? `<div class="day-problems" style="border:1px solid var(--border);border-radius:var(--radius-sm);overflow:hidden;">${items}</div>`
    : `<p class="muted small">(Chưa có bài)</p>`;
}

function countSolved(pids, pmap) {
  const list = (pids || []).filter((pid) => pmap[pid]);
  return { done: list.filter((pid) => pmap[pid].status?.solved).length, total: list.length };
}

function renderTraceTable(tr) {
  if (!tr || !tr.headers) return "";
  return `
    <div class="trace-box">
      <div class="trace-title">${esc(tr.title || "Chạy tay từng bước")}</div>
      ${tr.input ? `<div class="muted small" style="margin-bottom:6px;">Dữ liệu: <code>${esc(tr.input)}</code></div>` : ""}
      <div class="trace-scroll">
        <table class="theory-table trace-table">
          <thead><tr>${tr.headers.map((h) => `<th>${esc(h)}</th>`).join("")}</tr></thead>
          <tbody>${(tr.rows || []).map((r) => `<tr>${r.map((c) => `<td><code>${esc(c)}</code></td>`).join("")}</tr>`).join("")}</tbody>
        </table>
      </div>
      ${tr.note ? `<div class="small" style="margin-top:6px;">${renderProse(tr.note)}</div>` : ""}
    </div>`;
}

let _richCodeCounter = 0;

function fmtInlineRich(text, pmap, opts = {}) {
  if (text == null) return "";
  const tokens = [];
  const hold = (html) => {
    const id = tokens.length;
    tokens.push(html);
    return `\u0000T${id}\u0000`;
  };

  let src = String(text);
  // 1. Protect `inline code` first so bold/italic spans containing `code` never break
  src = src.replace(/`([^`]+)`/g, (_, inner) => {
    if (pmap && pmap[inner]) {
      return hold(
        `<button class="prob-inline-btn" onclick="openProblem('${esc(inner)}')" title="Mở bài: ${esc(pmap[inner].title)}"><code>${esc(inner)}</code></button>`
      );
    }
    return hold(`<code>${esc(inner)}</code>`);
  });

  // 2. Strip any accidental Markdown link syntax instead of printing raw [text](url)
  src = src.replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_, label, url) => {
    if (/^https?:\/\//i.test(url.trim())) {
      return hold(`<a href="${esc(url.trim())}" target="_blank" rel="noopener noreferrer">${esc(label)}</a>`);
    }
    return label;
  });

  // 3. Optionally convert legacy $...$ math inside older guides cleanly using hold()
  if (opts.convertLegacyMath) {
    src = src.replace(/\$([^$\n]+)\$/g, (_, inner) => {
      const cleaned = convertLegacyMathExpr(inner);
      return hold(`<code>${esc(cleaned)}</code>`);
    });
  }

  let out = esc(src)
    .replace(/\*\*((?:(?!\*\*).)+?)\*\*/g, "<strong>$1</strong>")
    .replace(/(^|[\s(>])\*([^\s*](?:[^*]*?[^\s*])?)\*(?=[\s.,;:!?)]|<|$)/g, "$1<em>$2</em>");

  for (let i = 0; i < tokens.length; i++) {
    out = out.split(`\u0000T${i}\u0000`).join(tokens[i]);
  }
  return out;
}

function renderLinesWithLists(text, pmap) {
  const lines = String(text || "").replace(/\r\n/g, "\n").split("\n");
  let html = "";
  let inList = false;
  for (const raw of lines) {
    const t = raw.trim();
    if (t.startsWith("- ")) {
      if (!inList) {
        html += "<ul>";
        inList = true;
      }
      html += `<li>${fmtInlineRich(t.slice(2), pmap)}</li>`;
    } else {
      if (inList) {
        html += "</ul>";
        inList = false;
      }
      if (t !== "") {
        html += `<p>${fmtInlineRich(t, pmap)}</p>`;
      }
    }
  }
  if (inList) html += "</ul>";
  return html;
}

function renderRichBlocks(blocks, pmap) {
  if (!blocks || !blocks.length) return "";
  return blocks
    .map((b) => {
      if (b.type === "heading") {
        const tag = b.level === 2 ? "h3" : b.level === 3 ? "h4" : "h5";
        return `<${tag} class="rich-h rich-h-${b.level}">${fmtInlineRich(b.text, pmap)}</${tag}>`;
      }
      if (b.type === "prose") {
        return `<p class="rich-p">${fmtInlineRich(b.text, pmap)}</p>`;
      }
      if (b.type === "formula") {
        return `<div class="formula-box"><code>${esc(b.text)}</code></div>`;
      }
      if (b.type === "callout") {
        const toneCls = b.tone === "warn" ? "callout-warn" : b.tone === "tip" ? "callout-tip" : "callout-info";
        return `<div class="callout ${toneCls}">${b.title ? `<h4>${esc(b.title)}</h4>` : ""}${renderLinesWithLists(b.text, pmap)}</div>`;
      }
      if (b.type === "list") {
        const tag = b.ordered ? "ol" : "ul";
        const itemsHtml = (b.items || [])
          .map((it) => {
            const txt = typeof it === "string" ? it : it.text;
            const subs = typeof it === "object" && it.subitems && it.subitems.length
              ? `<ul>${it.subitems.map((s) => `<li>${fmtInlineRich(s, pmap)}</li>`).join("")}</ul>`
              : "";
            const subcodes = typeof it === "object" && it.subcodes && it.subcodes.length
              ? it.subcodes.map((sc) => `<pre class="code-box subcode-box">${esc(sc.code)}</pre>`).join("")
              : "";
            return `<li style="margin-bottom:6px;">${fmtInlineRich(txt, pmap)}${subs}${subcodes}</li>`;
          })
          .join("");
        return `<${tag} class="rich-list">${itemsHtml}</${tag}>`;
      }
      if (b.type === "table") {
        const th = (b.headers || []).map((h) => `<th>${fmtInlineRich(h, pmap)}</th>`).join("");
        const trs = (b.rows || [])
          .map((r) => `<tr>${r.map((c) => `<td>${fmtInlineRich(c, pmap)}</td>`).join("")}</tr>`)
          .join("");
        return `<div class="theory-table-wrap"><table class="theory-table"><thead><tr>${th}</tr></thead><tbody>${trs}</tbody></table></div>`;
      }
      if (b.type === "code") {
        const cid = `rich-code-${++_richCodeCounter}`;
        return `
          <div class="section-block block-code-wrap">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;gap:8px;">
              <span class="muted small" style="font-weight:600;">${esc(b.title || "Minh họa")}</span>
              <button class="btn btn-sm btn-ghost" onclick="copyCodeById('${cid}', this)">Sao chép</button>
            </div>
            <pre class="code-box" id="${cid}">${esc(b.code || "")}</pre>
          </div>`;
      }
      if (b.type === "problems") {
        return `<div class="section-block">${b.title ? `<h4>${esc(b.title)}</h4>` : ""}${probListHtml(b.ids || [], pmap, { numbered: true })}</div>`;
      }
      if (b.type === "details") {
        return `
          <details class="guide-more" style="margin:12px 0;">
            <summary>${fmtInlineRich(b.summary, pmap)}</summary>
            <div style="padding-top:10px;">${renderRichBlocks(b.blocks || [], pmap)}</div>
          </details>`;
      }
      return "";
    })
    .join("");
}

window.switchHandbookTab = function (tabId) {
  state.activeHandbookTab = tabId;
  renderTheoryContent();
};

function renderExamHandbook(theory, pmap) {
  const hb = theory.exam_handbook;
  if (!hb) {
    return `<div class="theory-doc-inner"><p class="muted">Chưa có dữ liệu tổng hợp ôn thi.</p></div>`;
  }
  const tabs = hb.tabs || [];
  const activeTab = tabs.find((t) => t.id === state.activeHandbookTab) || tabs[0];

  const tabBtns = tabs
    .map(
      (t) => `<button class="btn btn-sm ${t.id === activeTab.id ? "btn-primary" : "btn-ghost"}" onclick="switchHandbookTab('${esc(t.id)}')">${esc(t.label)}</button>`
    )
    .join("");

  let bodyHtml = "";
  if (activeTab.id === "roadmap") {
    const introHtml = renderRichBlocks(activeTab.intro_blocks || [], pmap);
    const phaAHtml = (activeTab.pha_a || [])
      .map(
        (s) => `
      <section class="session-card">
        <h4 class="session-title">${fmtInlineRich(s.title, pmap)}</h4>
        ${renderRichBlocks(s.blocks || [], pmap)}
      </section>`
      )
      .join("");
    const phaBHtml = renderRichBlocks(activeTab.pha_b_blocks || [], pmap);
    bodyHtml = `${introHtml}<h3 class="rich-h rich-h-2">Pha A. Lộ trình nước rút trước Giữa kỳ (26/11 – 28/11)</h3>${phaAHtml}${phaBHtml}`;
  } else {
    bodyHtml = renderRichBlocks(activeTab.blocks || [], pmap);
  }

  return `
    <div class="theory-doc-inner">
      <div style="margin-bottom:14px;">
        <span class="badge badge-midterm">Tài liệu ôn thi TTUD</span>
        <h2 style="margin-top:6px;">${esc(hb.title)}</h2>
        <p class="muted prose-lead" style="margin-bottom:12px;">${esc(hb.subtitle)}</p>
        <div class="handbook-subtabs">${tabBtns}</div>
      </div>
      <div class="handbook-tab-body">
        <h3 style="margin-top:0;">${esc(activeTab.title)}</h3>
        ${bodyHtml}
      </div>
    </div>`;
}

function renderLessonChapter(chap, pmap) {
  const L = chap.lesson;
  const lp = L.learning_path || {};
  const pats = L.patterns || [];
  const preSecs = L.pre_sections || [];
  const postSecs = L.post_sections || [];
  const stage = (num, title, desc, pids) => {
    const c = countSolved(pids, pmap);
    return `
      <div class="path-stage">
        <div class="path-stage-head"><span class="guide-num">${num}</span><strong>${esc(title)}</strong>
          ${c.total ? `<span class="muted small" style="margin-left:auto;">AC ${c.done}/${c.total}</span>` : ""}</div>
        <div class="muted small" style="margin:4px 0 8px;">${desc}</div>
        ${pids ? probListHtml(pids, pmap, { numbered: true }) : ""}
      </div>`;
  };
  const lecLinks = (chap.source_lectures || [])
    .map((l) => `<a class="btn btn-sm btn-ghost" href="/api/lecture/${encodeURIComponent(l)}.pdf" target="_blank">${esc(l)}.pdf</a>`)
    .join(" ");

  const preHtml = preSecs
    .map(
      (s) => `
    <section class="deep-section-card" id="sec-${chap.id}-${esc(s.id)}">
      <h3>${esc(s.title)}</h3>
      ${renderRichBlocks(s.blocks || [], pmap)}
    </section>`
    )
    .join("");

  const postHtml = postSecs
    .map(
      (s) => `
    <section class="deep-section-card" id="sec-${chap.id}-${esc(s.id)}">
      <h3>${esc(s.title)}</h3>
      ${renderRichBlocks(s.blocks || [], pmap)}
    </section>`
    )
    .join("");

  const patHtml = pats
    .map(
      (p) => `
    <section class="pattern-card" id="pat-${chap.id}-${esc(p.id)}">
      <h3>${esc(p.name)}</h3>
      <div class="callout callout-tip">
        <h4>Khi nào dùng? (Dấu hiệu nhận biết)</h4>
        <ul>${(p.when || []).map((w) => `<li>${fmtInlineRich(w, pmap)}</li>`).join("")}</ul>
      </div>
      <div class="section-block"><h4>Ý tưởng cốt lõi</h4><p>${fmtInlineRich(p.idea, pmap)}</p></div>
      ${(p.steps || []).length ? `<div class="section-block"><h4>Bắt đầu code từ đâu?</h4><ol>${p.steps.map((s) => `<li style="margin-bottom:6px;">${fmtInlineRich(s, pmap)}</li>`).join("")}</ol></div>` : ""}
      ${(p.deep_blocks || []).length ? `<div class="deep-blocks-wrap">${renderRichBlocks(p.deep_blocks, pmap)}</div>` : ""}
      <div class="section-block">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
          <h4 style="margin:0;">Code mẫu chuẩn (1-based, có chú thích)</h4>
          <button class="btn btn-sm btn-ghost" onclick="copyCodeById('code-${chap.id}-${esc(p.id)}', this)">Sao chép</button>
        </div>
        <pre class="code-box" id="code-${chap.id}-${esc(p.id)}">${esc(p.template_cpp || "")}</pre>
      </div>
      ${renderTraceTable(p.trace)}
      ${(p.pitfalls || []).length ? `<div class="callout callout-warn"><h4>Lỗi hay gặp</h4><ul>${p.pitfalls.map((m) => `<li>${fmtInlineRich(m, pmap)}</li>`).join("")}</ul></div>` : ""}
      <div class="section-block"><h4>Bài luyện dạng này (dễ → khó)</h4>${probListHtml(p.problems, pmap, { numbered: true })}</div>
    </section>`
    )
    .join("");

  const tocBtns = [
    ...preSecs.map((s) => `<button class="btn btn-sm btn-ghost" onclick="scrollToPattern('sec-${chap.id}-${esc(s.id)}')">${esc(s.title.split(":")[0])}</button>`),
    ...pats.map((p) => `<button class="btn btn-sm btn-ghost" onclick="scrollToPattern('pat-${chap.id}-${esc(p.id)}')">${esc(p.name)}</button>`),
    ...postSecs.map((s) => `<button class="btn btn-sm btn-ghost" onclick="scrollToPattern('sec-${chap.id}-${esc(s.id)}')">${esc(s.title.split(":")[0])}</button>`),
  ].join("");

  return `
    <div class="theory-doc-inner">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;margin-bottom:12px;">
        <div>
          <span class="badge ${chap.track === "midterm" ? "badge-midterm" : "badge-final"}">${esc(chap.track === "midterm" ? "Giữa kỳ" : chap.track)}</span>
          <h2 style="margin-top:6px;">${esc(chap.title)}</h2>
        </div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;">${lecLinks}</div>
      </div>
      <div class="prose-lead">${renderProse(L.intro)}</div>

      <div class="section-block">
        <h4>Lộ trình chương</h4>
        <div class="path-grid">
          ${stage(1, "Đọc lý thuyết nền tảng & từng dạng", "Nắm cơ sở (Đệ quy/Call Stack hoặc 2 tính chất DP & 6 bước) → dấu hiệu → code mẫu → chạy tay.", null)}
          ${stage(2, "Bài mẫu có hướng dẫn kỹ", "Làm theo tab <strong>Hướng dẫn giải</strong> từng tầng, khung code đã được nạp sẵn vào Editor.", lp.guided)}
          ${stage(3, "Luyện tập", "Tự làm, chỉ mở gợi ý khi bí quá 15–20 phút.", lp.practice)}
          ${stage(4, "Đề thi thật", "Bấm giờ như đi thi.", lp.exam)}
        </div>
      </div>

      <div class="section-block">
        <h4>Mục lục nhanh trong chương</h4>
        <div class="pattern-toc">${tocBtns}</div>
      </div>
      ${preHtml}
      ${patHtml}
      ${postHtml}

      <details class="guide-more" style="margin-top:20px;">
        <summary>Tóm tắt slide gốc của chương</summary>
        ${chap.beginner_intuition ? `<div class="callout callout-info" style="margin-top:10px;"><h4>Trực giác ban đầu</h4>${renderProse(chap.beginner_intuition)}</div>` : ""}
        ${renderProse(chap.summary)}
        <ol>${(chap.how_to_think || []).map((t) => `<li>${renderProse(t)}</li>`).join("")}</ol>
        ${(chap.common_mistakes || []).length ? `<div class="callout callout-warn"><h4>Lưu ý bổ sung</h4><ul>${chap.common_mistakes.map((m) => `<li>${renderProse(m)}</li>`).join("")}</ul></div>` : ""}
        <pre class="code-box">${esc(chap.template_cpp || "")}</pre>
      </details>
    </div>`;
}

function renderLearningPath(theory, pmap) {
  const cards = theory.chapters
    .map((c) => {
      const all = c.problems || [];
      const cnt = countSolved(all, pmap);
      const pct = cnt.total ? Math.round((cnt.done * 100) / cnt.total) : 0;
      const L = c.lesson;
      const next = L
        ? [...(L.learning_path?.guided || []), ...(L.learning_path?.practice || []), ...(L.learning_path?.exam || [])].find((pid) => pmap[pid] && !pmap[pid].status?.solved)
        : all.find((pid) => pmap[pid] && !pmap[pid].status?.solved);
      return `
        <div class="surface path-chap-card">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
            <strong>${esc(c.title)}</strong>
            ${L ? `<span class="badge badge-official">Bài giảng chi tiết</span>` : `<span class="badge badge-medium">Tóm tắt</span>`}
          </div>
          <div class="muted small" style="margin:6px 0;">${L ? `${(L.patterns || []).length} dạng bài · ` : ""}AC ${cnt.done}/${cnt.total} bài</div>
          <div class="progress-bar"><div class="progress-fill" style="width:${pct}%"></div></div>
          <div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap;">
            <button class="btn btn-sm btn-ghost" onclick="openTheoryChapter('${c.id}')">Học lý thuyết</button>
            ${next ? `<button class="btn btn-sm btn-ghost" onclick="openProblem('${next}')">Làm bài tiếp theo: ${esc(pmap[next].title)}</button>` : ""}
          </div>
        </div>`;
    })
    .join("");
  return `
    <div class="theory-doc-inner">
      <h2>Lộ trình học theo chương</h2>
      <p class="muted prose-lead">Học theo thứ tự: <strong>Lý thuyết dạng bài → 2–3 bài mẫu có hướng dẫn → Luyện tập → Đề thi thật</strong>. Nếu chưa biết bắt đầu từ đâu, cứ bấm "Làm bài tiếp theo".</p>
    </div>
    <div class="path-chap-grid">${cards}</div>`;
}

function renderRecognition(theory, pmap) {
  const R = theory.recognition;
  const exLinks = (ids) =>
    (ids || []).filter((pid) => pmap[pid]).map((pid) => `<button class="btn-link small" onclick="openProblem('${pid}')">${esc(pmap[pid].title)}</button>`).join("<br>");
  return `
    <div class="theory-doc-inner">
      <h2>${esc(R.title)}</h2>
      <div class="prose-lead">${renderProse(R.intro)}</div>
      <div class="callout callout-tip">
        <h4>Quy trình 60 giây khi đọc đề</h4>
        <ol>${(R.checklist || []).map((s) => `<li style="margin-bottom:4px;">${renderProse(s)}</li>`).join("")}</ol>
      </div>
      <h3>1. Nhìn giới hạn n → đoán độ phức tạp</h3>
      <table class="theory-table">
        <thead><tr><th>Giới hạn</th><th>Độ phức tạp cho phép</th><th>Thường là</th></tr></thead>
        <tbody>${(R.limits || []).map((r) => `<tr><td><code>${esc(r.n)}</code></td><td><code>${esc(r.complexity)}</code></td><td>${renderProse(r.techniques)}</td></tr>`).join("")}</tbody>
      </table>
      <h3 style="margin-top:20px;">2. Đọc đề thấy từ khoá → nghĩ tới thuật toán</h3>
      <table class="theory-table">
        <thead><tr><th>Đề bài nói gì</th><th>Nghĩ ngay tới</th><th>Vì sao</th><th>Bài ví dụ</th></tr></thead>
        <tbody>${(R.keywords || []).map((r) => `<tr>
          <td><strong>${renderProse(r.signal)}</strong></td>
          <td>${(r.chapter && r.pattern) ? `<button class="btn-link small" onclick="openTheoryChapter('${r.chapter}', '${esc(r.pattern)}')">${esc(r.algorithm)}</button>` : `<span class="badge badge-midterm">${esc(r.algorithm)}</span>`}</td>
          <td class="small">${renderProse(r.why)}</td>
          <td>${exLinks(r.examples)}</td></tr>`).join("")}</tbody>
      </table>
      <h3 style="margin-top:20px;">3. Phân biệt các dạng dễ nhầm</h3>
      <table class="theory-table">
        <thead><tr><th>Câu hỏi</th><th>Nếu CÓ</th><th>Nếu KHÔNG</th></tr></thead>
        <tbody>${(R.confusions || []).map((r) => `<tr><td>${renderProse(r.question)}</td><td>${renderProse(r.yes)}</td><td>${renderProse(r.no)}</td></tr>`).join("")}</tbody>
      </table>
    </div>`;
}

window.onVtSearchInput = function (val) {
  state.vtSearchQuery = val || "";
  renderTheoryContent();
  const inp = document.getElementById("vt-search-input");
  if (inp) {
    inp.focus();
    inp.setSelectionRange(inp.value.length, inp.value.length);
  }
};

function formatVtCodeHtml(code) {
  return String(code || "")
    .split("\n")
    .map((line) => {
      const escaped = esc(line);
      if (/\[VT\d*/.test(line)) {
        return `<span class="vt-line-marker">${escaped}</span>`;
      }
      if (/^\s*\/\/\s*(->|\*)/.test(line)) {
        return `<span class="vt-line-variant">${escaped}</span>`;
      }
      return escaped;
    })
    .join("\n");
}

function renderVtCheatsheet(theory, pmap) {
  const vt = theory.cheatsheet_vt;
  if (!vt || !Array.isArray(vt.pages)) {
    return `<div class="theory-doc-inner"><p class="muted">Chưa nạp được dữ liệu Cheatsheet [VT].</p></div>`;
  }
  const q = (state.vtSearchQuery || "").trim().toLowerCase();
  const allSecs = vt.pages.flatMap((pg) => pg.sections || []);
  const tocHtml = allSecs
    .map(
      (s) => `<button class="btn btn-sm btn-ghost" onclick="scrollToPattern('${esc(s.id)}')">#${s.number}. ${esc(s.title.replace(/^\d+\.\s*/, "").split("(")[0].trim())}</button>`
    )
    .join("");

  const pagesHtml = vt.pages
    .map((pg) => {
      const secs = (pg.sections || []).filter((s) => {
        if (!q) return true;
        const hay = `${s.title} ${s.slot_hint || ""} ${s.note || ""} ${s.code || ""} ${(s.problems || []).join(" ")}`.toLowerCase();
        return hay.includes(q);
      });
      if (!secs.length) return "";
      const secCards = secs
        .map((s) => {
          const codeId = `vt-raw-${s.number}`;
          const probPills = (s.problems || [])
            .filter((pid) => pmap[pid])
            .map((pid) => {
              const p = pmap[pid];
              const ac = p.status?.solved ? "✓ " : "";
              return `<button class="topic-chip" onclick="openProblem('${esc(pid)}')" title="Mở bài ${esc(p.title)}">${ac}${esc(p.title)}</button>`;
            })
            .join("");
          return `
            <section class="vt-sec-card" id="${esc(s.id)}">
              <div class="vt-sec-head">
                <div>
                  <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin-bottom:4px;">
                    <span class="badge badge-slot">${esc(s.slot_hint || "Giữa kỳ")}</span>
                    ${s.vt_markers ? `<span class="badge badge-official">${s.vt_markers} mốc [VT]</span>` : ""}
                  </div>
                  <h3 style="margin:0;font-size:16px;">${esc(s.title)}</h3>
                </div>
                <button class="btn btn-sm btn-ghost" onclick="copyCodeById('${codeId}', this)">Sao chép khung C++</button>
              </div>
              ${s.note ? `<div class="callout callout-info small" style="margin:8px 0 10px;">${renderProse(s.note)}</div>` : ""}
              <pre class="code-box">${formatVtCodeHtml(s.code)}</pre>
              <pre id="${codeId}" class="hidden">${esc(s.code)}</pre>
              ${probPills ? `<div style="margin-top:10px;"><div class="muted small" style="margin-bottom:5px;font-weight:600;">Bài tập áp dụng trực tiếp khung này:</div><div style="display:flex;flex-wrap:wrap;gap:6px;">${probPills}</div></div>` : ""}
            </section>`;
        })
        .join("");
      return `<div class="vt-page-heading">${esc(pg.title)}</div>${secCards}`;
    })
    .join("");

  return `
    <div class="theory-doc-inner" style="max-width:98ch;">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;">
        <div>
          <span class="badge badge-midterm">Sổ tay Thực chiến 2 Mặt A4 · Chuẩn Đề 4 Bài</span>
          <h2 style="margin-top:6px;">${esc(vt.title)}</h2>
          <p class="muted prose-lead">${esc(vt.subtitle)}</p>
        </div>
      </div>
      <div class="callout callout-tip" style="margin-top:12px;">
        <h4>Quy ước đọc nhanh Mốc Biến Thể <code>// [VT]</code></h4>
        <ul>${(vt.conventions || []).map((c) => `<li>${renderProse(c)}</li>`).join("")}</ul>
      </div>
      <div class="vt-toolbar">
        <input id="vt-search-input" type="search" class="input-search" placeholder="Tìm nhanh trong Cheatsheet (vd: CBUS, LIS, Nurse, Ba lô, Matrix, [VT1], Deque)..." value="${esc(state.vtSearchQuery || "")}" oninput="onVtSearchInput(this.value)" />
        ${state.vtSearchQuery ? `<button class="btn btn-sm btn-ghost" onclick="onVtSearchInput('')">Xóa lọc</button>` : `<span class="muted small">11 khung code · Đầy đủ biến thể GK &amp; HUSTack</span>`}
      </div>
      ${!q ? `<div class="vt-toc-pills">${tocHtml}</div>` : ""}
      ${pagesHtml || `<p class="muted center-empty">Không tìm thấy khung code nào khớp từ khóa <strong>${esc(state.vtSearchQuery)}</strong>.</p>`}
    </div>`;
}

window.copyCodeById = function (id, btn) {
  const el = document.getElementById(id);
  if (!el) return;
  navigator.clipboard?.writeText(el.textContent);
  if (btn) {
    btn.textContent = "Đã chép";
    setTimeout(() => { btn.textContent = "Sao chép"; }, 1400);
  }
};

function getPatternLabelMap() {
  const m = {};
  for (const chap of state.bootstrap?.theory?.chapters || []) {
    for (const pat of chap.lesson?.patterns || []) {
      m[pat.id] = pat.name;
    }
  }
  return m;
}

function renderProblemBankFilters() {
  const topicSel = document.getElementById("filter-topic");
  const curVal = topicSel.value;
  topicSel.innerHTML = `<option value="all">Tất cả chuyên đề</option>` +
    Object.entries(TOPIC_LABELS)
      .map(([k, v]) => `<option value="${k}">${esc(v)}</option>`)
      .join("");
  if (curVal) topicSel.value = curVal;

  const patSel = document.getElementById("filter-pattern");
  if (patSel) {
    const curPat = patSel.value;
    const patCounts = {};
    (state.bootstrap.problems || []).forEach((p) => {
      if (p.pattern) patCounts[p.pattern] = (patCounts[p.pattern] || 0) + 1;
    });
    const usedPats = new Set();
    let groupsHtml = "";
    for (const chap of state.bootstrap?.theory?.chapters || []) {
      const pats = (chap.lesson?.patterns || []).filter((pat) => patCounts[pat.id]);
      if (!pats.length) continue;
      const opts = pats
        .map((pat) => {
          usedPats.add(pat.id);
          return `<option value="${esc(pat.id)}">${esc(pat.name)} (${patCounts[pat.id]})</option>`;
        })
        .join("");
      groupsHtml += `<optgroup label="${esc(chap.title || chap.id)}">${opts}</optgroup>`;
    }
    const extraPats = Object.keys(patCounts)
      .filter((k) => !usedPats.has(k))
      .sort()
      .map((k) => `<option value="${esc(k)}">${esc(k)} (${patCounts[k]})</option>`)
      .join("");
    patSel.innerHTML = `<option value="all">Tất cả kỹ thuật</option>` + groupsHtml + extraPats;
    if (curPat) patSel.value = curPat;
  }

  const strip = document.getElementById("topic-stats-strip");
  const byTopic = state.bootstrap.stats.by_topic || {};
  strip.innerHTML = Object.entries(TOPIC_LABELS)
    .filter(([k]) => byTopic[k])
    .map(([k, label]) => {
      const s = byTopic[k];
      return `<button class="topic-chip ${topicSel.value === k ? "active" : ""}" onclick="pickTopicFilter('${k}')">
        ${esc(label)}: <strong>${s.solved}/${s.total}</strong>
      </button>`;
    })
    .join("");
}

window.pickTopicFilter = function (topic) {
  const sel = document.getElementById("filter-topic");
  sel.value = sel.value === topic ? "all" : topic;
  renderProblemBankFilters();
  renderProblemTable();
};

function renderProblemTable() {
  const q = document.getElementById("search-input").value.trim().toLowerCase();
  const track = document.getElementById("filter-track").value;
  const slotFilter = document.getElementById("filter-slot")?.value || "all";
  const topic = document.getElementById("filter-topic").value;
  const pattern = document.getElementById("filter-pattern")?.value || "all";
  const eloBand = document.getElementById("filter-elo")?.value || "all";
  const year = document.getElementById("filter-year").value;
  const status = document.getElementById("filter-status").value;
  const mistakes = state.bootstrap?.mistakes || {};

  const rows = state.bootstrap.problems.filter((p) => {
    if (track === "midterm") {
      if (!(p.track === "midterm" || p.allow_midterm)) return false;
    } else if (track !== "all" && p.track !== track) {
      return false;
    }
    if (slotFilter !== "all" && String(p.midterm_slot || "") !== slotFilter) return false;
    if (topic !== "all" && p.topic !== topic) return false;
    if (pattern !== "all" && p.pattern !== pattern) return false;
    if (eloBand !== "all") {
      if (!p.elo) return false;
      const elo = Number(p.elo || 1200);
      if (eloBand === "easy" && elo >= 1100) return false;
      if (eloBand === "med" && (elo < 1100 || elo >= 1400)) return false;
      if (eloBand === "hard" && (elo < 1400 || elo >= 1700)) return false;
      if (eloBand === "vhard" && elo < 1700) return false;
    }
    if (status === "solved" && !p.status?.solved) return false;
    if (status === "unsolved" && (p.judge_available === false || p.status?.solved)) return false;
    if (status === "mistakes" && (!mistakes[p.id] || mistakes[p.id].resolved)) return false;
    if (status === "mistakes_all" && !mistakes[p.id]) return false;
    if (year !== "all" && p.source?.contest_id !== year && !p.exam_tags.some((t) => t.includes(year))) return false;
    if (q) {
      const hay = `${p.id} ${p.title} ${p.source?.code || ""} ${p.source?.contest_id || ""} ${p.pattern || ""} ${p.exam_tags.join(" ")} ${TOPIC_LABELS[p.topic] || ""}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });

  const tbody = document.getElementById("problems-tbody");
  if (!rows.length) {
    tbody.innerHTML = `<tr><td colspan="7" class="muted center-empty">Không có bài nào khớp bộ lọc.</td></tr>`;
    return;
  }

  tbody.innerHTML = rows
    .map((p) => {
      const solved = Boolean(p.status?.solved);
      const tried = !solved && (p.status?.attempts || 0) > 0;
      const mRec = mistakes[p.id];
      const stHtml = solved
        ? `<span class="badge verdict-AC">AC</span>`
        : tried
        ? `<span class="badge verdict-WA">${esc(p.status.last_verdict)}</span>`
        : `<span class="muted">—</span>`;
      const mistakeBadge = mRec && !mRec.resolved
        ? `<span class="badge badge-mistake" title="${esc(mRec.note || "Trong sổ lỗi")}">${esc(mRec.tag || "Sổ lỗi")} (${mRec.fail_count})</span>`
        : "";
      const trackBadge = p.source
        ? `<span class="badge badge-exam">HUSTack</span>`
        : p.track === "midterm"
          ? `<span class="badge badge-midterm">Giữa kỳ</span>`
          : p.allow_midterm
          ? `<span class="badge badge-midterm">GK + CK</span>`
          : `<span class="badge badge-final">Cuối kỳ</span>`;
      const slotBadge = p.midterm_slot
        ? ` <span class="badge badge-slot" title="Vị trí câu trong đề Giữa kỳ 4 bài">GK Câu ${p.midterm_slot}</span>`
        : "";
      const tagsHtml = (p.exam_tags || [])
        .map((t) => `<span class="badge badge-exam">${esc(t)}</span>`)
        .join("");
      const testBadge = p.judge_available === false
        ? `<span class="muted small">Chạy thử</span>`
        : p.has_official_tests
        ? `<span class="badge badge-official">${p.test_count} test đề gốc</span>`
        : `<span class="badge badge-gen">${p.test_count} ${p.source ? "test tự sinh" : "test chuẩn hóa"}</span>`;
      const problemMeta = p.source
        ? `<code>${esc(p.source.problem_id)}</code>`
        : `<code>${esc(p.id)}</code> · ${p.time_limit_ms} ms ${p.has_checker ? "· Checker đa nghiệm" : ""}`;

      return `
        <tr>
          <td>${stHtml}${mistakeBadge ? `<div style="margin-top:4px;">${mistakeBadge}</div>` : ""}</td>
          <td>
            <div style="font-weight:600;cursor:pointer;" onclick="openProblem('${p.id}')">${esc(p.title)}</div>
            <div class="muted small">${problemMeta}</div>
          </td>
          <td>
            <div>${trackBadge}${slotBadge}</div>
            <div class="muted small" style="margin-top:3px;">${esc(TOPIC_LABELS[p.topic] || p.topic)}</div>
          </td>
          <td><div class="tag-list">${tagsHtml}</div></td>
          <td>
            <div style="display:flex;gap:5px;align-items:center;flex-wrap:wrap;">
              ${p.elo ? `<span class="badge badge-elo">${p.elo}</span>` : ""}
              <span class="badge ${diffBadgeClass(p.difficulty)}">${esc(p.difficulty)}</span>
            </div>
          </td>
          <td>${testBadge}</td>
          <td style="text-align:right;"><button class="btn btn-sm btn-ghost" onclick="openProblem('${p.id}')">Mở bài</button></td>
        </tr>`;
    })
    .join("");
}

function initEditor() {
  const ta = document.getElementById("code-editor");
  state.editor = CodeMirror.fromTextArea(ta, {
    mode: "text/x-c++src",
    theme: state.theme === "dark" ? "dracula" : "default",
    lineNumbers: true,
    gutters: ["CodeMirror-linenumbers", "cm-bp-gutter"],
    matchBrackets: true,
    autoCloseBrackets: true,
    indentUnit: 4,
    tabSize: 4,
    indentWithTabs: false,
    extraKeys: {
      "Ctrl-Enter": () => runSample(),
      "Ctrl-Shift-Enter": () => submitSolution(),
    },
  });
  state.editor.setValue(STARTER_CPP);
  if (typeof window.attachCppAutocomplete === "function") {
    const enabled = localStorage.getItem("ttud_autocomplete") !== "false";
    state.autocomplete = window.attachCppAutocomplete(state.editor, { enabled });
  }
  if (typeof window.createCppDebugger === "function") {
    state.debugger = window.createCppDebugger(state.editor, {
      apiPost,
      getStdin: () => document.getElementById("custom-input")?.value || "",
      onShowDebugTab: () => setRightTab("debug"),
    });
  }
  state.editor.on("change", () => {
    if (!state.currentProblem) return;
    document.getElementById("draft-status").textContent = "Đang lưu nháp...";
    clearTimeout(state.draftTimer);
    const pid = state.currentProblem.id;
    const code = state.editor.getValue();
    state.draftTimer = setTimeout(async () => {
      await apiPost("/api/draft", { problem_id: pid, code });
      document.getElementById("draft-status").textContent = "Đã lưu nháp";
    }, 600);
  });
}

function setLeftTab(tabName) {
  document.querySelectorAll("#left-subtabs .sub-tab").forEach((b) => {
    b.classList.toggle("active", b.dataset.ltab === tabName);
  });
  document.querySelectorAll(".ltab-pane").forEach((p) => {
    p.classList.toggle("active", p.id === `ltab-${tabName}`);
  });
}

function setRightTab(tabName) {
  document.querySelectorAll(".judge-tabs .sub-tab").forEach((b) => {
    b.classList.toggle("active", b.dataset.rtab === tabName);
  });
  document.querySelectorAll(".rtab-pane").forEach((p) => {
    p.classList.toggle("active", p.id === `rtab-${tabName}`);
  });
  if (state.debugger) state.debugger.onTabChanged(tabName);
}

window.openProblem = async function (pid) {
  if (state.debugger) state.debugger.onProblemChanged();
  switchView("arena");
  const prob = await apiGet(`/api/problem/${encodeURIComponent(pid)}`);
  state.currentProblem = prob;

  const canJudge = prob.judge_available !== false;
  const sourceLink = document.getElementById("arena-source-link");
  const sourceUrl = prob.source?.url;
  const hasSourceLink = sourceUrl?.startsWith("https://hustack.soict.ai/");
  if (hasSourceLink) sourceLink.href = sourceUrl;
  else sourceLink.removeAttribute("href");
  sourceLink.classList.toggle("hidden", !hasSourceLink);
  document.getElementById("btn-submit").classList.toggle("hidden", !canJudge);
  document.getElementById("btn-stress-test").classList.toggle("hidden", !canJudge || Boolean(prob.source && !prob.has_gen));

  document.getElementById("arena-title").textContent = prob.title;
  const trackBadge = prob.source
    ? `<span class="badge badge-exam">HUSTack</span>`
    : `<span class="badge ${prob.track === "midterm" || prob.allow_midterm ? "badge-midterm" : "badge-final"}">${prob.track === "midterm" ? "Giữa kỳ" : prob.allow_midterm ? "Giữa kỳ & Cuối kỳ" : "Cuối kỳ"}</span>`;
  document.getElementById("arena-badges").innerHTML = `
    ${trackBadge}
    ${prob.midterm_slot ? `<span class="badge badge-slot">GK Câu ${prob.midterm_slot}</span>` : ""}
    ${prob.elo ? `<span class="badge badge-elo">Elo ${prob.elo}</span>` : ""}
    <span class="badge ${diffBadgeClass(prob.difficulty)}">${esc(prob.difficulty)}</span>
    ${prob.status?.solved ? `<span class="badge verdict-AC">Đã AC</span>` : ""}
    ${prob.has_checker ? `<span class="badge badge-official">Multi-Answer Checker</span>` : ""}
  `;
  document.getElementById("arena-exam-tags").innerHTML = (prob.exam_tags || [])
    .map((t) => `<span class="badge badge-exam">${esc(t)}</span>`)
    .join("");
  document.getElementById("arena-tl").textContent = canJudge
    ? `Time Limit: ${prob.time_limit_ms} ms · ${prob.test_count} ${prob.source ? "test tự sinh" : "test cases"}`
    : "Chưa có bộ test chấm cục bộ";

  document.getElementById("btn-open-theory").onclick = () => openTheoryChapter(prob.theory_chapter || "chap1");

  const statement = document.getElementById("prob-statement");
  statement.classList.toggle("contest-statement", Boolean(prob.source));
  if (prob.source) statement.textContent = prob.statement;
  else statement.innerHTML = renderProse(prob.statement);
  for (const [id, spec] of [["prob-input", prob.input_spec], ["prob-output", prob.output_spec]]) {
    const element = document.getElementById(id);
    element.parentElement.classList.toggle("hidden", Boolean(prob.source) && !spec);
    element.innerHTML = renderProse(spec);
  }

  const samplesHtml = (prob.samples || [])
    .map(
      (s, i) => `
      <div class="sample-box">
        <div class="sample-head">
          <span>Ví dụ #${i + 1}</span>
          <button class="btn-link small" onclick="loadSampleIntoRunner(${i})">Nạp vào Input</button>
        </div>
        <div class="io-grid">
          <div><div class="io-label">Input</div><pre class="io-pre">${esc(s.input)}</pre></div>
          <div><div class="io-label">Output</div><pre class="io-pre">${esc(s.output)}</pre></div>
        </div>
      </div>`
    )
    .join("");
  const noSamples = canJudge ? "Không có ví dụ đính kèm. Xem tab Bộ Test." : "Đề gốc chưa có cặp Input/Output mẫu.";
  document.getElementById("prob-samples").innerHTML = samplesHtml || `<p class="muted">${noSamples}</p>`;
  document.getElementById("btn-copy-sample1").classList.toggle("hidden", Boolean(prob.source) && !prob.samples?.length);

  // Huong dan giai mo dan tung tang
  renderGuideLadder(prob);

  const comp = prob.complexity || {};
  document.getElementById("prob-complexity").innerHTML = `
    <div><strong>Thời gian:</strong> <code>${esc(comp.time || "—")}</code> · <strong>Bộ nhớ:</strong> <code>${esc(comp.space || "—")}</code></div>
  `;

  // Notes
  document.getElementById("note-textarea").value = prob.note || "";
  document.getElementById("note-status").textContent = "Đã tải ghi chú";

  // History
  renderHistory(prob.submissions || []);

  // Tests folder
  document.getElementById("test-count").textContent = (prob.test_names || []).length;
  document.getElementById("tests-dir-path").textContent = prob.tests_dir || "";
  document.getElementById("test-preview-box").classList.add("hidden");
  document.getElementById("test-preview-list").innerHTML = (prob.test_names || [])
    .map((tn) => `<button class="test-chip" onclick="previewTest('${esc(tn)}', this)">Test #${esc(tn)}</button>`)
    .join("");

  // Load draft, else guided skeleton (unless in active exam), else starter
  const inActiveExam = Boolean(state.activeExam);
  const skeleton = !inActiveExam ? prob.guide?.skeleton_cpp : null;
  if (prob.draft && prob.draft.trim()) {
    const initialCode = inActiveExam ? stripTodoLines(prob.draft) : prob.draft;
    state.editor.setValue(initialCode);
    document.getElementById("draft-status").textContent = inActiveExam
      ? "Đã nạp bản nháp (đã bỏ TODO)"
      : "Đã nạp bản nháp";
  } else if (skeleton) {
    state.editor.setValue(skeleton);
    document.getElementById("draft-status").textContent = "Khung code có sẵn — điền vào các chỗ TODO";
  } else {
    state.editor.setValue(STARTER_CPP);
    document.getElementById("draft-status").textContent = inActiveExam ? "Chế độ Thi thử (Không gợi ý)" : "Template mới";
  }
  setTimeout(() => state.editor.refresh(), 20);

  // Lock mindset/hints/tests tabs during active exam
  const mindsetTabBtn = document.querySelector('#left-subtabs .sub-tab[data-ltab="mindset"]');
  const testsTabBtn = document.querySelector('#left-subtabs .sub-tab[data-ltab="tests"]');
  const theoryBtn = document.getElementById("btn-open-theory");
  if (inActiveExam) {
    if (mindsetTabBtn) mindsetTabBtn.innerHTML = "Hướng dẫn giải 🔒";
    if (testsTabBtn) testsTabBtn.classList.add("hidden");
    if (theoryBtn) theoryBtn.classList.add("hidden");
  } else {
    if (mindsetTabBtn) mindsetTabBtn.innerHTML = "Hướng dẫn giải";
    if (testsTabBtn) testsTabBtn.classList.toggle("hidden", !canJudge);
    if (theoryBtn) theoryBtn.classList.toggle("hidden", !prob.theory_chapter);
  }
  renderArenaExamStrip();

  // Preload Sample #1 into custom runner
  if (prob.samples && prob.samples.length > 0) {
    document.getElementById("custom-input").value = prob.samples[0].input;
  } else {
    document.getElementById("custom-input").value = "";
  }
  document.getElementById("sample-output").textContent = 'Nhấn "Chạy thử" (Ctrl+Enter) để biên dịch và thực thi với Input bên trái.';
  document.getElementById("sample-run-meta").textContent = "";
  document.getElementById("verdict-pill-badge").innerHTML = "";
  document.getElementById("verdict-container").innerHTML = canJudge
    ? `<div class="muted center-empty">Nhấn <strong>Nộp bài</strong> (Ctrl+Shift+Enter) để chấm trên toàn bộ ${prob.test_count} test case.</div>`
    : `<div class="muted center-empty">Mở đề gốc trên HUSTack để nộp bài.</div>`;
  setLeftTab("statement");
  setRightTab("sample");
};

function stripTodoLines(code) {
  if (!code) return "";
  const lines = String(code).replace(/\r\n/g, "\n").split("\n");
  const filtered = lines.filter((line) => !/\/\/\s*TODO\b|\/\*\s*TODO\b/i.test(line));
  return filtered.join("\n").replace(/\n{3,}/g, "\n\n").trimEnd() + "\n";
}

function findPatternForProblem(pid, patternId) {
  for (const chap of state.bootstrap?.theory?.chapters || []) {
    for (const pat of chap.lesson?.patterns || []) {
      if ((patternId && pat.id === patternId) || (pat.problems || []).includes(pid)) {
        return { chap, pat };
      }
    }
  }
  return null;
}

function getVisualizerForProblem(prob) {
  const pid = prob.id || "";
  const pat = prob.guide?.pattern || "";
  const topic = prob.topic || "";
  if (pid.includes("tsp") || pat === "dp-state") return "tsp-bitmask";
  if (pid.includes("longest-inc") || pat === "dp-subseq") return "lis";
  if (topic === "dp-knapsack" || pat === "dp-knapsack" || pid.includes("coin")) return "dp-table";
  if (topic === "backtrack-gen" || topic === "branch-bound") return "backtracking";
  if (topic === "prefix-sum" || topic === "two-pointers") return "prefix-window";
  return null;
}

function getSolutionUnlockMode() {
  return state.bootstrap?.settings?.solution_unlock_mode || "locked";
}

function isSolutionUnlocked(prob) {
  if (getSolutionUnlockMode() === "always") return true;
  const st = state.bootstrap?.problems?.find((x) => x.id === prob.id)?.status;
  if (st?.solved) return true;
  if ((st?.attempts || 0) >= 3) return true;
  return false;
}

window.toggleSolutionUnlockMode = async function () {
  const cur = getSolutionUnlockMode();
  const next = cur === "always" ? "locked" : "always";
  if (!state.bootstrap.settings) state.bootstrap.settings = {};
  state.bootstrap.settings.solution_unlock_mode = next;
  await apiPost("/api/settings", { key: "solution_unlock_mode", value: next });
  drawGuideLadder();
};

function buildGuideSteps(prob) {
  const g = prob.guide;
  const hintsHtml = (prob.hints || []).length
    ? `<ul>${prob.hints.map((h) => `<li>${renderProse(h)}</li>`).join("")}</ul>`
    : "";
  const walkthroughHtml = Array.isArray(g?.walkthrough) && g.walkthrough.length
    ? `<ol class="guide-walkthrough">${g.walkthrough.map((w) => `<li>${renderProse(w)}</li>`).join("")}</ol>`
    : "";
  const pitfallsHtml = Array.isArray(g?.pitfalls) && g.pitfalls.length
    ? `<div class="callout callout-warn" style="margin-top:10px;"><strong>Bẫy hay gặp:</strong><ul>${g.pitfalls.map((p) => `<li>${renderProse(p)}</li>`).join("")}</ul></div>`
    : "";
  const solCode = g?.annotated_cpp || prob.ref_cpp || "// Không có code mẫu";
  const solution = {
    title: g?.annotated_cpp ? "Lời giải chi tiết (C++17 có chú thích)" : "Lời giải đầy đủ (C++17)",
    isSolution: true,
    html: `<pre class="code-box">${esc(solCode)}</pre>
      <button class="btn btn-sm btn-ghost" onclick="loadGuideCode('ref')">Nạp lời giải vào Editor</button>`,
  };
  if (!g) {
    return [
      { title: "Nhận dạng & Phân tích", html: renderProse(prob.mindset) || `<p class="muted">Chưa có phân tích.</p>` },
      { title: "Gợi ý cách làm", html: hintsHtml || `<p class="muted">Chưa có gợi ý.</p>` },
      solution,
    ];
  }
  return [
    { title: "Nhận dạng dạng bài", html: renderProse(g.recognize) },
    {
      title: "Ý tưởng & Giải thích từng bước",
      html: renderProse(g.idea) + walkthroughHtml + pitfallsHtml +
        (prob.mindset ? `<details class="guide-more"><summary>Phân tích thêm</summary>${renderProse(prob.mindset)}${hintsHtml}</details>` : ""),
    },
    { title: "Mã giả", html: `<pre class="code-box">${esc(g.pseudocode || "")}</pre>` },
    {
      title: "Khung code (điền vào chỗ TODO)",
      html: `<pre class="code-box">${esc(g.skeleton_cpp || "")}</pre>
        <button class="btn btn-sm btn-ghost" onclick="loadGuideCode('skeleton')">Nạp khung vào Editor</button>`,
    },
    solution,
  ];
}

function renderGuideLadder(prob) {
  state.guideOpened = 1;
  state.guideSteps = buildGuideSteps(prob);
  const found = findPatternForProblem(prob.id, prob.guide?.pattern);
  const vizTab = getVisualizerForProblem(prob);
  const vizBtn = vizTab
    ? `<button class="btn-link small" style="margin-left:10px;" onclick="openVisualizer('${vizTab}')">Mở Visualizer →</button>`
    : "";
  state.guidePatternLink = (found || vizBtn)
    ? `<div class="guide-pattern-link">
         ${found ? `Thuộc dạng: <strong>${esc(found.pat.name)}</strong> <button class="btn-link small" onclick="openTheoryChapter('${found.chap.id}', '${esc(found.pat.id)}')">Xem bài giảng dạng này →</button>` : ""}
         ${vizBtn}
       </div>`
    : "";
  drawGuideLadder();
}

function drawGuideLadder() {
  const el = document.getElementById("prob-guide-ladder");
  const compBox = document.getElementById("prob-complexity-box");
  if (state.activeExam) {
    if (compBox) compBox.classList.add("hidden");
    el.innerHTML = `
      <div class="callout callout-warn">
        <h4>🔒 Đang trong thời gian Thi thử (120 phút)</h4>
        <p style="margin:6px 0 0;">Toàn bộ Nhận dạng dạng bài, Gợi ý, Mã giả, Khung code và Lời giải mẫu được khóa lại để bạn rèn khả năng tự phân tích đề như trong phòng thi thật. Sau khi bấm <strong>Nộp đề &amp; Kết thúc thi</strong>, toàn bộ hướng dẫn sẽ mở lại kèm nhận xét chi tiết cho từng câu.</p>
      </div>`;
    return;
  }
  if (compBox) compBox.classList.remove("hidden");
  const prob = state.currentProblem;
  const mode = getSolutionUnlockMode();
  const solUnlocked = prob ? isSolutionUnlocked(prob) : true;
  const st = prob ? state.bootstrap?.problems?.find((x) => x.id === prob.id)?.status : null;
  const attempts = st?.attempts || 0;
  const modeBar = `
    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px;font-size:12px;">
      <span class="muted">Chế độ lời giải: <strong>${mode === "always" ? "Luôn xem được" : "Khóa đến khi AC hoặc 3 lần nộp"}</strong></span>
      <button class="btn btn-sm btn-ghost" onclick="toggleSolutionUnlockMode()">${mode === "always" ? "Đổi sang Khóa tự động" : "Bật Luôn xem được"}</button>
    </div>`;

  const steps = state.guideSteps || [];
  el.innerHTML = modeBar + state.guidePatternLink + steps
    .map((s, i) => {
      const open = i < state.guideOpened;
      if (s.isSolution && !solUnlocked) {
        return `<div class="guide-step locked"><div class="guide-step-head"><span class="guide-num">${i + 1}</span>${esc(s.title)}
          <span class="muted small" style="margin-left:auto;">🔒 Cần AC hoặc nộp ${Math.max(0, 3 - attempts)} lần nữa (hoặc bật Luôn xem được)</span>
        </div></div>`;
      }
      if (open) {
        return `<div class="guide-step open"><div class="guide-step-head"><span class="guide-num">${i + 1}</span>${esc(s.title)}</div>
          <div class="guide-step-body prose">${s.html}</div></div>`;
      }
      const isNext = i === state.guideOpened;
      return `<div class="guide-step locked"><div class="guide-step-head"><span class="guide-num">${i + 1}</span>${esc(s.title)}
          ${isNext ? `<button class="btn btn-sm btn-ghost" style="margin-left:auto;" onclick="openNextGuideStep()">${i === steps.length - 1 ? "Xem lời giải" : "Mở tầng này"}</button>` : `<span class="muted small" style="margin-left:auto;">Đang khoá</span>`}
        </div></div>`;
    })
    .join("");
}

window.openNextGuideStep = function () {
  const steps = state.guideSteps || [];
  if (state.guideOpened === steps.length - 1 && !confirm("Bạn chắc chắn muốn xem lời giải đầy đủ? Hãy thử tự code từ khung trước nhé!")) return;
  state.guideOpened = Math.min(steps.length, state.guideOpened + 1);
  drawGuideLadder();
};

window.loadGuideCode = function (kind) {
  const prob = state.currentProblem;
  if (!prob || !state.editor) return;
  const code = kind === "ref" ? prob.ref_cpp : prob.guide?.skeleton_cpp;
  if (code && confirm("Thay thế toàn bộ code trong Editor?")) state.editor.setValue(code);
};

window.loadSampleIntoRunner = function (idx) {
  const s = state.currentProblem?.samples?.[idx];
  if (!s) return;
  document.getElementById("custom-input").value = s.input;
  setRightTab("sample");
};

window.previewTest = async function (tname, btn) {
  if (!state.currentProblem) return;
  document.querySelectorAll(".test-chip").forEach((c) => c.classList.remove("active"));
  btn.classList.add("active");
  const d = await apiGet(`/api/problem/${encodeURIComponent(state.currentProblem.id)}/test-preview?name=${encodeURIComponent(tname)}`);
  document.getElementById("test-preview-box").classList.remove("hidden");
  document.getElementById("test-preview-title").textContent = `Test #${d.name} (In: ${d.input_size} B, Out: ${d.output_size} B)`;
  document.getElementById("test-preview-in").textContent = d.input;
  document.getElementById("test-preview-out").textContent = d.output;
};

function renderHistory(subs) {
  document.getElementById("hist-count").textContent = subs.length;
  const el = document.getElementById("history-list");
  if (!subs.length) {
    el.innerHTML = `<p class="muted">Bạn chưa nộp bài này lần nào.</p>`;
    return;
  }
  window._lastHistorySubs = subs;
  el.innerHTML = subs
    .map(
      (s, i) => `
      <div class="hist-item">
        <div class="hist-top">
          <div style="display:flex;gap:8px;align-items:center;">
            <span class="badge verdict-${esc(s.verdict)}">${esc(s.verdict)}</span>
            <strong>${s.passed}/${s.total} test</strong>
            <span class="muted small mono-meta">${s.max_time_ms} ms</span>
          </div>
          <span class="muted small">${esc(s.created_at)}</span>
        </div>
        <div style="margin-top:8px;display:flex;gap:10px;">
          <button class="btn-link small" onclick="loadSubmissionCode(${i})">Nạp code này vào Editor</button>
          <button class="btn-link small" onclick="viewSubmissionResult(${i})">Xem chi tiết chấm</button>
        </div>
      </div>`
    )
    .join("");
}

window.loadSubmissionCode = function (idx) {
  const s = window._lastHistorySubs?.[idx];
  if (s && state.editor) {
    state.editor.setValue(s.code || "");
  }
};

window.viewSubmissionResult = function (idx) {
  const s = window._lastHistorySubs?.[idx];
  if (s) {
    renderVerdictResult(s);
    setRightTab("verdict");
  }
};

function renderLineDiffHtml(expected, actual) {
  const eLines = String(expected || "").replace(/\r\n/g, "\n").split("\n");
  const aLines = String(actual || "").replace(/\r\n/g, "\n").split("\n");
  const maxL = Math.max(eLines.length, aLines.length);
  let firstDiff = -1;
  for (let i = 0; i < maxL; i++) {
    if ((eLines[i] || "").trimEnd() !== (aLines[i] || "").trimEnd()) {
      firstDiff = i;
      break;
    }
  }
  const fmt = (lines, cls) =>
    lines
      .map((ln, idx) =>
        idx === firstDiff
          ? `<span class="${cls}">${esc(ln)}</span>`
          : esc(ln)
      )
      .join("\n");
  return {
    firstDiff,
    expHtml: fmt(eLines, "diff-line-exp"),
    actHtml: fmt(aLines, "diff-line-act"),
  };
}

window.loadCustomInputFromPreview = function (text) {
  document.getElementById("custom-input").value = text || "";
  setRightTab("sample");
};

window.saveMistakeBox = async function () {
  if (!state.currentProblem) return;
  const pid = state.currentProblem.id;
  const tag = document.getElementById("mistake-tag-sel")?.value || "";
  const note = document.getElementById("mistake-note-inp")?.value || "";
  const resolved = Boolean(document.getElementById("mistake-resolved-chk")?.checked);
  const res = await apiPost("/api/mistake", { problem_id: pid, tag, note, resolved });
  if (res.mistake) {
    if (!state.bootstrap.mistakes) state.bootstrap.mistakes = {};
    state.bootstrap.mistakes[pid] = res.mistake;
    renderProblemTable();
    const stEl = document.getElementById("mistake-save-status");
    if (stEl) stEl.textContent = "Đã lưu vào Sổ lỗi!";
  }
};

function renderMistakeBoxHtml(pid) {
  const m = state.bootstrap?.mistakes?.[pid];
  if (!m) return "";
  const tags = ["", "Tràn số (long long)", "Sai biên / off-by-one", "Quên reset biến", "TLE thuật toán", "Đọc nhầm đề", "Lỗi cú pháp / STL", "Khác"];
  return `
    <div class="callout callout-warn" style="margin-top:12px;">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
        <strong>Sổ lỗi cá nhân</strong>
        <span class="muted small">Số lần gặp lỗi: ${m.fail_count || 1}</span>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:8px;align-items:center;">
        <select id="mistake-tag-sel" class="select-input">
          ${tags.map((t) => `<option value="${esc(t)}" ${m.tag === t ? "selected" : ""}>${t || "-- Chọn loại lỗi --"}</option>`).join("")}
        </select>
        <input id="mistake-note-inp" class="input-search" style="flex:1;min-width:180px;" placeholder="Ghi chú ngắn để nhớ lỗi này..." value="${esc(m.note || "")}" />
        <label style="font-size:12px;display:inline-flex;align-items:center;gap:4px;">
          <input type="checkbox" id="mistake-resolved-chk" ${m.resolved ? "checked" : ""} /> Đã khắc phục
        </label>
        <button class="btn btn-sm btn-primary" onclick="saveMistakeBox()">Lưu sổ lỗi</button>
        <span id="mistake-save-status" class="muted small"></span>
      </div>
    </div>`;
}

function renderVerdictResult(res) {
  const container = document.getElementById("verdict-container");
  const pill = document.getElementById("verdict-pill-badge");
  pill.innerHTML = `<span class="badge verdict-${esc(res.verdict)}" style="margin-left:6px;">${esc(res.verdict)} ${res.passed}/${res.total}</span>`;

  const labelMap = {
    AC: "AC — Accepted (Đạt toàn bộ test kiểm thử)",
    WA: "WA — Wrong Answer (Kết quả không khớp)",
    TLE: "TLE — Time Limit Exceeded (Vượt giới hạn thời gian)",
    RE: "RE — Runtime Error (Lỗi khi thực thi)",
    CE: "CE — Compile Error (Lỗi biên dịch)",
  };

  let html = `
    <div class="verdict-banner verdict-${esc(res.verdict)}">
      <span>${labelMap[res.verdict] || esc(res.verdict)}</span>
      <span>Passed: ${res.passed}/${res.total} · Max Time: ${res.max_time_ms} ms</span>
    </div>
  `;

  if (res.compile_error) {
    html += `<div class="io-label">Chi tiết lỗi biên dịch (g++):</div><pre class="io-pre">${esc(res.compile_error)}</pre>`;
    html += renderMistakeBoxHtml(res.problem_id || state.currentProblem?.id);
    container.innerHTML = html;
    return;
  }

  const details = res.details || [];
  window._lastVerdictDetails = details;
  html += `<div class="tc-grid">` +
    details
      .map(
        (d, idx) =>
          `<button class="tc-pill verdict-${esc(d.verdict)}" onclick="showTestDetail(${idx})">
            #${esc(d.test)} ${esc(d.verdict)} (${d.time_ms}ms)
          </button>`
      )
      .join("") +
    `</div><div id="verdict-detail-box"></div>` +
    renderMistakeBoxHtml(res.problem_id || state.currentProblem?.id);

  container.innerHTML = html;

  // Auto-open first failing test
  const firstBad = details.findIndex((d) => d.verdict !== "AC");
  if (firstBad !== -1) showTestDetail(firstBad);
}

window.showTestDetail = function (idx) {
  const d = window._lastVerdictDetails?.[idx];
  const box = document.getElementById("verdict-detail-box");
  if (!d || !box) return;
  if (d.verdict === "AC") {
    box.innerHTML = `<div class="diff-box"><span class="badge verdict-AC">Test #${esc(d.test)} AC</span> — Thời gian chạy: <strong>${d.time_ms} ms</strong>.</div>`;
    return;
  }
  if (d.verdict === "SKIP") {
    box.innerHTML = `<div class="diff-box">${esc(d.note || "Đã bỏ qua")}</div>`;
    return;
  }
  const diff = renderLineDiffHtml(d.expected_preview, d.actual_preview);
  window._lastDiffInput = d.input_preview || "";
  box.innerHTML = `
    <div class="diff-box">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;gap:8px;flex-wrap:wrap;">
        <strong>Chi tiết Test #${esc(d.test)} (<span class="badge verdict-${esc(d.verdict)}">${esc(d.verdict)}</span>)</strong>
        <div style="display:flex;gap:8px;align-items:center;">
          ${diff.firstDiff >= 0 ? `<span class="muted small">Khác nhau đầu tiên tại dòng ${diff.firstDiff + 1}</span>` : ""}
          ${d.checker_msg ? `<span class="muted small">Checker: ${esc(d.checker_msg)}</span>` : ""}
          <button class="btn btn-sm btn-ghost" onclick="loadCustomInputFromPreview(window._lastDiffInput)">Nạp input vào Chạy thử</button>
        </div>
      </div>
      <div class="diff-cols">
        <div><div class="io-label">Input</div><pre class="io-pre">${esc(d.input_preview || "")}</pre></div>
        <div><div class="io-label">Kết quả đúng (Expected)</div><pre class="io-pre">${diff.expHtml}</pre></div>
        <div><div class="io-label">Output của bạn (Actual)</div><pre class="io-pre">${diff.actHtml}</pre></div>
      </div>
    </div>
  `;
};

async function runSample() {
  if (!state.currentProblem || state.busyJudge) return;
  state.busyJudge = true;
  const btn = document.getElementById("btn-run-sample");
  btn.disabled = true;
  btn.textContent = "Đang chạy...";
  setRightTab("sample");
  document.getElementById("sample-output").textContent = "Đang biên dịch bằng g++ -O2 -std=c++17...";
  try {
    const res = await apiPost("/api/run-sample", {
      problem_id: state.currentProblem.id,
      code: state.editor.getValue(),
      custom_input: document.getElementById("custom-input").value,
    });
    if (res.verdict === "CE") {
      document.getElementById("sample-run-meta").textContent = "Compile Error";
      document.getElementById("sample-output").textContent = res.compile_error;
    } else if (res.verdict === "OK") {
      document.getElementById("sample-run-meta").textContent = `Hoàn tất trong ${res.time_ms} ms`;
      document.getElementById("sample-output").textContent = res.output || "(Output rỗng)";
    } else {
      document.getElementById("sample-run-meta").textContent = `${res.verdict} (${res.time_ms} ms)`;
      document.getElementById("sample-output").textContent = `${res.stderr || ""}\n${res.output || ""}`.trim();
    }
  } catch (e) {
    document.getElementById("sample-output").textContent = "Lỗi kết nối tới local server: " + e.message;
  } finally {
    state.busyJudge = false;
    btn.disabled = false;
    btn.innerHTML = 'Chạy thử <kbd>Ctrl+↵</kbd>';
  }
}

async function submitSolution() {
  if (!state.currentProblem || state.currentProblem.judge_available === false || state.busyJudge) return;
  state.busyJudge = true;
  const btn = document.getElementById("btn-submit");
  btn.disabled = true;
  btn.textContent = "Đang chấm...";
  setRightTab("verdict");
  document.getElementById("verdict-container").innerHTML = `<div class="muted center-empty">Đang biên dịch C++17 và chấm từng test case...</div>`;

  try {
    const pid = state.currentProblem.id;
    const res = await apiPost("/api/submit", {
      problem_id: pid,
      code: state.editor.getValue(),
    });
    renderVerdictResult(res);

    // Sync global stats & problem status
    if (res.stats) state.bootstrap.stats = res.stats;
    const p = state.bootstrap.problems.find((x) => x.id === pid);
    if (p && res.problem_status) p.status = res.problem_status;
    if (res.mistake) {
      if (!state.bootstrap.mistakes) state.bootstrap.mistakes = {};
      state.bootstrap.mistakes[pid] = res.mistake;
    }
    onExamProblemSubmitted(pid, res);
    updateTopStats();
    renderRoadmap();
    renderProblemBankFilters();
    renderProblemTable();
    drawGuideLadder();

    // Reload history silently
    const full = await apiGet(`/api/problem/${encodeURIComponent(pid)}`);
    renderHistory(full.submissions || []);
  } catch (e) {
    document.getElementById("verdict-container").innerHTML = `<div class="verdict-banner verdict-CE">Lỗi khi chấm: ${esc(e.message)}</div>`;
  } finally {
    state.busyJudge = false;
    btn.disabled = false;
    btn.innerHTML = 'Nộp bài <kbd>Ctrl+⇧+↵</kbd>';
  }
}

async function runStressTest() {
  if (!state.currentProblem || state.currentProblem.judge_available === false || state.busyJudge) return;
  const pid = state.currentProblem.id;
  const summary = state.bootstrap?.problems?.find((x) => x.id === pid);
  if (summary && !summary.has_gen) {
    setRightTab("verdict");
    document.getElementById("verdict-container").innerHTML = `<div class="callout callout-warn">Bài này chưa có file sinh test ngẫu nhiên (<code>gen.py</code>) nên chưa hỗ trợ Stress test.</div>`;
    return;
  }
  state.busyJudge = true;
  const btn = document.getElementById("btn-stress-test");
  if (btn) { btn.disabled = true; btn.textContent = "Đang stress test..."; }
  setRightTab("verdict");
  document.getElementById("verdict-container").innerHTML = `<div class="muted center-empty">Đang sinh tối đa 60 test ngẫu nhiên từ <code>gen.py</code> và đối chiếu với <code>ref.cpp</code>...</div>`;

  try {
    const res = await apiPost("/api/stress-test", {
      problem_id: pid,
      code: state.editor.getValue(),
      max_iters: 60,
    });
    const box = document.getElementById("verdict-container");
    if (res.status === "CE") {
      box.innerHTML = `<div class="verdict-banner verdict-CE">CE — Lỗi biên dịch</div><pre class="io-pre">${esc(res.compile_error || "")}</pre>`;
    } else if (res.status === "PASSED") {
      box.innerHTML = `<div class="verdict-banner verdict-AC"><span>Stress test PASSED</span><span>Đã kiểm tra ${res.iters} test ngẫu nhiên khớp với ref.cpp! ${esc(res.note || "")}</span></div>`;
    } else if (res.status === "FOUND") {
      const diff = renderLineDiffHtml(res.expected_preview, res.actual_preview);
      window._lastDiffInput = res.input_preview || "";
      box.innerHTML = `
        <div class="verdict-banner verdict-${esc(res.verdict)}">
          <span>Tìm thấy test phản ví dụ ở lần #${res.iter} (seed=${res.seed}) — ${esc(res.verdict)}</span>
          <button class="btn btn-sm btn-ghost" onclick="loadCustomInputFromPreview(window._lastDiffInput)">Nạp input vào Chạy thử</button>
        </div>
        <div class="diff-cols">
          <div><div class="io-label">Input</div><pre class="io-pre">${esc(res.input_preview || "")}</pre></div>
          <div><div class="io-label">Kết quả đúng (ref.cpp)</div><pre class="io-pre">${diff.expHtml}</pre></div>
          <div><div class="io-label">Output của bạn</div><pre class="io-pre">${diff.actHtml}</pre></div>
        </div>`;
    } else {
      box.innerHTML = `<div class="verdict-banner verdict-CE">Lỗi: ${esc(res.error || "Không rõ")}</div>`;
    }
  } catch (e) {
    document.getElementById("verdict-container").innerHTML = `<div class="verdict-banner verdict-CE">Lỗi Stress test: ${esc(e.message)}</div>`;
  } finally {
    state.busyJudge = false;
    if (btn) { btn.disabled = false; btn.textContent = "Stress test"; }
  }
}

function bindEvents() {
  document.querySelectorAll(".nav-tab").forEach((b) => {
    b.onclick = () => {
      const view = b.dataset.view;
      if (view === "arena" && !document.getElementById("prob-statement").innerHTML && state.currentProblem) {
        openProblem(state.currentProblem.id);
      } else {
        switchView(view);
      }
    };
  });
  const brandHome = document.getElementById("brand-home");
  brandHome.onclick = () => switchView("roadmap");
  brandHome.onkeydown = (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      switchView("roadmap");
    }
  };

  document.getElementById("theme-toggle").onclick = async () => {
    const next = state.theme === "dark" ? "light" : "dark";
    applyTheme(next);
    await apiPost("/api/settings", { key: "theme", value: next });
  };

  document.querySelectorAll("#roadmap-mode-switch .filter-pill").forEach((b) => {
    b.onclick = () => {
      state.roadmapMode = b.dataset.rmode;
      document.querySelectorAll("#roadmap-mode-switch .filter-pill").forEach((x) => x.classList.toggle("active", x === b));
      renderRoadmap();
    };
  });

  document.querySelectorAll("#roadmap-track-filter .filter-pill").forEach((b) => {
    b.onclick = () => {
      state.roadmapTrack = b.dataset.track;
      document.querySelectorAll("#roadmap-track-filter .filter-pill").forEach((x) => x.classList.toggle("active", x === b));
      renderRoadmap();
    };
  });

  ["search-input", "filter-track", "filter-slot", "filter-topic", "filter-pattern", "filter-elo", "filter-year", "filter-status"].forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.addEventListener("input", () => {
      renderProblemBankFilters();
      renderProblemTable();
    });
  });

  document.getElementById("btn-back-list").onclick = () => switchView("problems");

  document.querySelectorAll("#left-subtabs .sub-tab").forEach((b) => {
    b.onclick = () => setLeftTab(b.dataset.ltab);
  });
  document.querySelectorAll(".judge-tabs .sub-tab").forEach((b) => {
    b.onclick = () => setRightTab(b.dataset.rtab);
  });

  document.getElementById("btn-template").onclick = () => {
    if (confirm("Đặt lại nội dung Editor về template C++ cơ bản?")) {
      state.editor.setValue(STARTER_CPP);
    }
  };

  document.getElementById("btn-copy-sample1").onclick = () => loadSampleIntoRunner(0);
  document.getElementById("btn-run-sample").onclick = runSample;
  const stBtn = document.getElementById("btn-stress-test");
  if (stBtn) stBtn.onclick = runStressTest;
  document.getElementById("btn-submit").onclick = submitSolution;

  const acBtn = document.getElementById("btn-autocomplete-toggle");
  if (acBtn && state.autocomplete) {
    const syncAcBtn = () => {
      const on = state.autocomplete.isEnabled();
      acBtn.textContent = on ? "Gợi ý: Bật" : "Gợi ý: Tắt";
      acBtn.classList.toggle("btn-toggle-on", on);
    };
    syncAcBtn();
    acBtn.onclick = () => {
      const next = !state.autocomplete.isEnabled();
      state.autocomplete.setEnabled(next);
      localStorage.setItem("ttud_autocomplete", String(next));
      syncAcBtn();
      state.editor.focus();
    };
  }

  document.getElementById("btn-font-dec").onclick = () => {
    state.fontSize = Math.max(11, state.fontSize - 1);
    document.querySelector(".CodeMirror").style.fontSize = state.fontSize + "px";
    state.editor.refresh();
  };
  document.getElementById("btn-font-inc").onclick = () => {
    state.fontSize = Math.min(22, state.fontSize + 1);
    document.querySelector(".CodeMirror").style.fontSize = state.fontSize + "px";
    state.editor.refresh();
  };

  // File upload + drag & drop .cpp
  document.getElementById("cpp-file-input").onchange = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    file.text().then((txt) => {
      state.editor.setValue(txt);
      document.getElementById("draft-status").textContent = `Đã mở ${file.name}`;
    });
    e.target.value = "";
  };

  const dz = document.getElementById("editor-dropzone");
  const ov = document.getElementById("drop-overlay");
  dz.addEventListener("dragover", (e) => {
    e.preventDefault();
    ov.classList.remove("hidden");
  });
  dz.addEventListener("dragleave", () => ov.classList.add("hidden"));
  dz.addEventListener("drop", (e) => {
    e.preventDefault();
    ov.classList.add("hidden");
    const f = e.dataTransfer?.files?.[0];
    if (f) {
      f.text().then((txt) => {
        state.editor.setValue(txt);
        document.getElementById("draft-status").textContent = `Đã nạp ${f.name}`;
      });
    }
  });

  // Notes autosave
  document.getElementById("note-textarea").addEventListener("input", () => {
    if (!state.currentProblem) return;
    document.getElementById("note-status").textContent = "Đang lưu ghi chú...";
    clearTimeout(state.noteTimer);
    const pid = state.currentProblem.id;
    const content = document.getElementById("note-textarea").value;
    state.noteTimer = setTimeout(async () => {
      await apiPost("/api/notes", { problem_id: pid, content });
      document.getElementById("note-status").textContent = "Đã lưu ghi chú!";
    }, 500);
  });
}

// ============================================================================
// MOCK EXAM (GIỮA KỲ 4 BÀI × 2.5Đ · CUỐI KỲ 5 BÀI × 2.0Đ · SLOT DRILL)
// ============================================================================
const EXAM_STORAGE_KEY = "ttud_active_exam_v1";

function formatMMSS(sec) {
  const s = Math.max(0, Math.floor(sec));
  const m = Math.floor(s / 60);
  const r = s % 60;
  return `${String(m).padStart(2, "0")}:${String(r).padStart(2, "0")}`;
}

function defaultWeightsFor(problemIds, mode = "exam") {
  const n = (problemIds || []).length || 4;
  if (mode === "drill" || n === 1) return [2.5];
  const w = Math.round((10.0 / n) * 100) / 100;
  return Array.from({ length: n }, () => w);
}

function getExamMaxScore(ex) {
  if (!ex) return 10.0;
  if (typeof ex.maxScore === "number" && ex.maxScore > 0) return ex.maxScore;
  const ws = ex.weights || defaultWeightsFor(ex.problemIds, ex.mode);
  return Math.round(ws.reduce((a, b) => a + Number(b || 0), 0) * 100) / 100;
}

function getProblemWeightInExam(ex, idx) {
  const ws = ex?.weights;
  if (Array.isArray(ws) && typeof ws[idx] === "number") return ws[idx];
  const def = defaultWeightsFor(ex?.problemIds, ex?.mode);
  return def[idx] || 2.5;
}

function saveActiveExam() {
  if (state.activeExam) {
    localStorage.setItem(EXAM_STORAGE_KEY, JSON.stringify(state.activeExam));
  } else {
    localStorage.removeItem(EXAM_STORAGE_KEY);
  }
}

function getExamRemainingSec(ex) {
  if (!ex) return 0;
  const refMs = ex.isPaused && ex.pausedAtMs ? ex.pausedAtMs : Date.now();
  return Math.max(0, Math.floor((ex.endTimeMs - refMs) / 1000));
}

function updateExamTimerUI() {
  const pill = document.getElementById("nav-exam-timer-pill");
  const ex = state.activeExam;
  if (!ex) {
    if (pill) {
      pill.classList.add("hidden");
      pill.classList.remove("paused");
    }
    return;
  }
  const remSec = getExamRemainingSec(ex);
  const label = formatMMSS(remSec);
  const urgentSec = ex.mode === "drill" ? 180 : 600;
  if (pill) {
    pill.classList.remove("hidden");
    pill.textContent = ex.isPaused ? `⏸ ${label}` : label;
    pill.classList.toggle("paused", Boolean(ex.isPaused));
  }
  const bigTimers = document.querySelectorAll(".js-exam-timer");
  bigTimers.forEach((el) => {
    el.textContent = ex.isPaused ? `⏸ ${label}` : label;
    el.classList.toggle("urgent", !ex.isPaused && remSec <= urgentSec);
    el.classList.toggle("paused", Boolean(ex.isPaused));
  });
}

window.togglePauseExam = function () {
  const ex = state.activeExam;
  if (!ex) return;
  if (ex.isPaused) {
    const pausedDelta = Math.max(0, Date.now() - (ex.pausedAtMs || Date.now()));
    ex.endTimeMs += pausedDelta;
    ex.totalPausedMs = (ex.totalPausedMs || 0) + pausedDelta;
    ex.isPaused = false;
    ex.pausedAtMs = null;
    saveActiveExam();
    startExamTimerLoop();
  } else {
    ex.isPaused = true;
    ex.pausedAtMs = Date.now();
    saveActiveExam();
    if (state.examTimerInterval) {
      clearInterval(state.examTimerInterval);
      state.examTimerInterval = null;
    }
    updateExamTimerUI();
  }
  renderArenaExamStrip();
  if (state.currentView === "exam") renderExamView();
};

function restoreActiveExam() {
  try {
    const raw = localStorage.getItem(EXAM_STORAGE_KEY);
    if (!raw) return;
    const ex = JSON.parse(raw);
    if (ex && ex.endTimeMs && Array.isArray(ex.problemIds) && ex.problemIds.length >= 1 && ex.problemIds.length <= 6) {
      if (!Array.isArray(ex.weights) || ex.weights.length !== ex.problemIds.length) {
        ex.weights = defaultWeightsFor(ex.problemIds, ex.mode);
      }
      ex.maxScore = getExamMaxScore(ex);
      const refMs = ex.isPaused && ex.pausedAtMs ? ex.pausedAtMs : Date.now();
      if (refMs >= ex.endTimeMs) {
        state.activeExam = ex;
        finishExam(true);
      } else {
        state.activeExam = ex;
        if (ex.isPaused) {
          updateExamTimerUI();
        } else {
          startExamTimerLoop();
        }
      }
    }
  } catch (e) {
    localStorage.removeItem(EXAM_STORAGE_KEY);
  }
}

function startExamTimerLoop() {
  if (state.examTimerInterval) clearInterval(state.examTimerInterval);
  const tick = () => {
    if (!state.activeExam) {
      updateExamTimerUI();
      clearInterval(state.examTimerInterval);
      state.examTimerInterval = null;
      return;
    }
    updateExamTimerUI();
    if (!state.activeExam.isPaused && getExamRemainingSec(state.activeExam) <= 0) {
      finishExam(true);
    }
  };
  tick();
  if (!state.activeExam?.isPaused) {
    state.examTimerInterval = setInterval(tick, 1000);
  }
}

function computeExamCurrentTotal(ex) {
  if (!ex || !ex.results) return 0;
  return Object.values(ex.results).reduce((acc, r) => acc + (r.bestScore || 0), 0);
}

function onExamProblemSubmitted(pid, res) {
  if (!state.activeExam) return;
  const idx = state.activeExam.problemIds.indexOf(pid);
  if (idx === -1) return;
  const maxPts = getProblemWeightInExam(state.activeExam, idx);
  const total = Math.max(1, res.total || 1);
  const passed = res.passed || 0;
  const score = Math.round((maxPts * passed / total) * 100) / 100;
  const cur = state.activeExam.results[pid] || {
    bestScore: 0,
    maxScore: maxPts,
    passed: 0,
    total: total,
    verdict: "",
    attempts: 0,
  };
  cur.maxScore = maxPts;
  cur.attempts += 1;
  if (score > cur.bestScore || (score === cur.bestScore && res.verdict === "AC") || cur.verdict === "") {
    cur.bestScore = score;
    cur.passed = passed;
    cur.total = total;
    cur.verdict = res.verdict;
  }
  state.activeExam.results[pid] = cur;
  saveActiveExam();
  renderArenaExamStrip();
  if (state.currentView === "exam") renderExamView();
}

function renderArenaExamStrip() {
  const strip = document.getElementById("arena-exam-strip");
  if (!strip) return;
  const ex = state.activeExam;
  if (!ex) {
    strip.classList.add("hidden");
    strip.innerHTML = "";
    return;
  }
  strip.classList.remove("hidden");
  const remSec = getExamRemainingSec(ex);
  const maxScore = getExamMaxScore(ex);
  const totalScore = computeExamCurrentTotal(ex).toFixed(2);
  const urgentSec = ex.mode === "drill" ? 180 : 600;
  const pillsHtml = ex.problemIds
    .map((pid, idx) => {
      const w = getProblemWeightInExam(ex, idx);
      const r = ex.results[pid] || { bestScore: 0, verdict: "" };
      const isCur = state.currentProblem?.id === pid;
      const stCls = r.bestScore >= w - 0.01 ? "solved" : r.bestScore > 0 ? "partial" : "";
      const qLabel = ex.mode === "drill" && ex.drillSlot ? `Câu ${ex.drillSlot}` : `Câu ${idx + 1}`;
      return `<button class="exam-prob-pill ${isCur ? "active" : ""} ${stCls}" onclick="openProblem('${pid}')">
        ${qLabel} (${(r.bestScore || 0).toFixed(2)}/${w.toFixed(1)}đ)
      </button>`;
    })
    .join("");

  const modeBadge = ex.mode === "drill"
    ? `<span class="badge badge-slot">⚡ Slot Drill</span>`
    : `<span class="badge ${ex.track === "midterm" ? "badge-midterm" : "badge-final"}">${ex.track === "midterm" ? `Thi thử Giữa kỳ (${ex.problemIds.length} bài)` : `Thi thử Cuối kỳ (${ex.problemIds.length} bài)`}</span>`;

  strip.innerHTML = `
    <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
      ${modeBadge}
      <strong>${esc(ex.title)}</strong>
      <div class="exam-prob-pills">${pillsHtml}</div>
    </div>
    <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
      <span>Điểm tạm tính: <strong>${totalScore} / ${maxScore.toFixed(1)}</strong></span>
      <span class="exam-timer-big js-exam-timer ${!ex.isPaused && remSec <= urgentSec ? "urgent" : ""} ${ex.isPaused ? "paused" : ""}">${ex.isPaused ? `⏸ ${formatMMSS(remSec)}` : formatMMSS(remSec)}</span>
      <button class="btn btn-sm ${ex.isPaused ? "btn-secondary" : "btn-ghost"}" onclick="togglePauseExam()" title="${ex.isPaused ? "Tiếp tục tính giờ làm bài" : "Tạm dừng đồng hồ khi có việc bận"}">${ex.isPaused ? "▶ Tiếp tục" : "⏸ Tạm dừng"}</button>
      <button class="btn btn-sm btn-ghost" onclick="switchView('exam'); renderExamView();">Bảng đề</button>
      <button class="btn btn-sm btn-primary" onclick="confirmFinishExam()">Nộp &amp; Kết thúc</button>
    </div>
  `;
}

window.startPresetExam = function (presetId) {
  if (state.activeExam && !confirm("Bạn đang có một phiên thi/luyện chưa nộp. Bắt đầu đề mới sẽ hủy phiên đang làm. Tiếp tục?")) {
    return;
  }
  const presets = state.bootstrap?.mock_exams?.presets || [];
  const p = presets.find((x) => x.id === presetId);
  if (!p) return;
  launchExamSession(p.id, p.title, p.track, p.problems, p.teacher_intro, {
    weights: p.weights,
    durationSec: 7200,
    mode: "exam",
  });
};

window.startSlotDrill = async function (slotNum, targetMins) {
  if (state.activeExam && !confirm("Bạn đang có một phiên thi/luyện chưa nộp. Bắt đầu lượt Luyện Câu mới sẽ hủy phiên đang làm. Tiếp tục?")) {
    return;
  }
  const payload = {
    track: "midterm",
    drill_slot: Number(slotNum),
    duration_minutes: Number(targetMins) || 30,
    preset_level: state.examRandomLevel || "standard",
    archetype: state.examArchetype || "standard_2025",
    avoid_solved: !!state.examAvoidSolved,
    avoid_recent: !!state.examAvoidRecent,
  };
  if (payload.preset_level === "custom") {
    const rawMin = Number(state.examCustomEloMin) || 800;
    const rawMax = Number(state.examCustomEloMax) || 2000;
    payload.target_elo_min = Math.min(rawMin, rawMax);
    payload.target_elo_max = Math.max(rawMin, rawMax);
  }
  try {
    const res = await apiPost("/api/exam/generate", payload);
    if (!res || res.error || !Array.isArray(res.problems) || !res.problems.length) {
      throw new Error(res?.error || "Không chọn được bài cho Slot Drill");
    }
    launchExamSession(res.exam_id, res.title, "midterm", res.problems, res.teacher_intro, {
      weights: res.weights || [2.5],
      durationSec: res.duration_seconds || (Number(targetMins) || 30) * 60,
      mode: "drill",
      drillSlot: Number(slotNum),
    });
  } catch (err) {
    alert("Không thể khởi tạo phiên Luyện Câu: " + err.message);
  }
};

window.startRandomExam = async function (track) {
  if (state.activeExam && !confirm("Bạn đang có một phiên thi/luyện chưa nộp. Bắt đầu đề mới sẽ hủy phiên đang làm. Tiếp tục?")) {
    return;
  }

  const payload = {
    track,
    preset_level: state.examRandomLevel || "standard",
    archetype: state.examArchetype || "standard_2025",
    avoid_solved: !!state.examAvoidSolved,
    avoid_recent: !!state.examAvoidRecent,
  };
  if (payload.preset_level === "custom") {
    const rawMin = Number(state.examCustomEloMin) || 800;
    const rawMax = Number(state.examCustomEloMax) || 2000;
    payload.target_elo_min = Math.min(rawMin, rawMax);
    payload.target_elo_max = Math.max(rawMin, rawMax);
  }

  try {
    const res = await apiPost("/api/exam/generate", payload);
    if (!res || res.error || !Array.isArray(res.problems) || res.problems.length === 0) {
      throw new Error(res?.error || "Không sinh được đề từ server");
    }
    launchExamSession(
      res.exam_id || `rand-${track}-${Date.now()}`,
      res.title || (track === "midterm" ? "Đề Giữa kỳ 4 Bài Ngẫu nhiên" : "Đề Cuối kỳ 5 Bài Ngẫu nhiên"),
      res.track || track,
      res.problems,
      res.teacher_intro || "",
      {
        weights: res.weights,
        durationSec: res.duration_seconds || 7200,
        mode: "exam",
      }
    );
    return;
  } catch (err) {
    console.warn("Fallback to client-side random exam generator:", err);
  }

  const allProbs = (state.bootstrap?.problems || []).filter((p) => p.track !== "practice" && p.judge_available !== false);
  const isMid = track === "midterm";
  const pool = isMid
    ? allProbs.filter(
        (p) =>
          (p.track === "midterm" || p.allow_midterm) &&
          p.midterm_slot >= 1 &&
          p.midterm_slot <= 4 &&
          p.theory_chapter !== "chap5" &&
          !String(p.topic || "").startsWith("graph") &&
          !/đồ thị|cây khung|spanning tree|dijkstra|kruskal|bipartite|tarjan/i.test(p.title || "")
      )
    : allProbs;

  const picked = new Set();
  const pickOne = (slot, fallbackFn) => {
    let cands = pool.filter((p) => !picked.has(p.id) && p.midterm_slot === slot);
    if (!cands.length && fallbackFn) cands = pool.filter((p) => !picked.has(p.id) && fallbackFn(p));
    if (!cands.length) cands = pool.filter((p) => !picked.has(p.id));
    const unsolved = state.examAvoidSolved ? cands.filter((p) => !p.status?.solved) : [];
    const usePool = unsolved.length ? unsolved : cands;
    const chosen = usePool[Math.floor(Math.random() * usePool.length)];
    if (chosen) picked.add(chosen.id);
    return chosen?.id;
  };

  let pids = [];
  if (isMid) {
    const q1 = pickOne(1, (p) => p.elo <= 950);
    const q2 = pickOne(2, (p) => ["prefix-sum", "two-pointers", "stl-basic"].includes(p.topic));
    const q3 = pickOne(3, (p) => ["backtrack-gen", "branch-bound"].includes(p.topic));
    const q4 = pickOne(4, (p) => ["dp-1d", "dp-knapsack", "dp-subseq", "dp-grid"].includes(p.topic));
    pids = [q1, q2, q3, q4].filter(Boolean);
  } else {
    const q1 = pickOne(1, (p) => p.elo <= 1150);
    const q2 = pickOne(2, (p) => ["prefix-sum", "two-pointers", "graph-shortest-mst"].includes(p.topic));
    const q3 = pickOne(3, (p) => ["backtrack-gen", "graph-traversal"].includes(p.topic));
    const q4 = pickOne(4, (p) => ["dp-1d", "dp-knapsack", "dp-subseq", "dp-grid"].includes(p.topic));
    const q5 = pickOne(null, (p) => p.elo >= 1600);
    pids = [q1, q2, q3, q4, q5].filter(Boolean);
  }

  const pmap = getProblemMap();
  const avgElo = pids.length
    ? Math.round(pids.reduce((s, id) => s + (pmap[id]?.elo || 1200), 0) / pids.length)
    : 1200;
  const title = isMid
    ? `Đề Giữa kỳ 4 Bài Ngẫu nhiên (TB Elo ${avgElo})`
    : `Đề Cuối kỳ 5 Bài Ngẫu nhiên (TB Elo ${avgElo})`;
  const intro = isMid
    ? "Đề Giữa kỳ 4 bài (2.5đ × 4 = 10.0đ, 120 phút, không Graph): Câu 1 Mảng/Map, Câu 2 2 Con trỏ/Prefix/STL, Câu 3 Quay lui/Nhánh cận, Câu 4 Quy hoạch động."
    : "Đề Cuối kỳ 5 bài (2.0đ × 5 = 10.0đ, 120 phút): bao phủ toàn bộ học phần gồm Đồ thị, Cây khung, Đường đi ngắn nhất và Bitmask DP.";
  launchExamSession(`rand-${track}-${Date.now()}`, title, track, pids, intro, {
    weights: defaultWeightsFor(pids, "exam"),
    durationSec: 7200,
    mode: "exam",
  });
};

function launchExamSession(examId, title, track, problemIds, teacherIntro, opts = {}) {
  const now = Date.now();
  const mode = opts.mode || "exam";
  const durationSec = Number(opts.durationSec) || 7200;
  const weights = Array.isArray(opts.weights) && opts.weights.length === problemIds.length
    ? opts.weights.map(Number)
    : defaultWeightsFor(problemIds, mode);
  const maxScore = Math.round(weights.reduce((a, b) => a + b, 0) * 100) / 100;
  const results = {};
  problemIds.forEach((pid, idx) => {
    results[pid] = { bestScore: 0, maxScore: weights[idx], passed: 0, total: 0, verdict: "", attempts: 0 };
  });
  state.activeExam = {
    examId,
    title,
    track,
    mode,
    drillSlot: opts.drillSlot || null,
    teacherIntro: teacherIntro || "",
    problemIds,
    weights,
    maxScore,
    startTimeMs: now,
    endTimeMs: now + durationSec * 1000,
    durationSec,
    isPaused: false,
    pausedAtMs: null,
    totalPausedMs: 0,
    results,
  };
  state.lastFinishedExam = null;
  saveActiveExam();
  startExamTimerLoop();
  renderExamView();
  if (problemIds[0]) {
    openProblem(problemIds[0]);
  }
}

window.confirmFinishExam = function () {
  if (!state.activeExam) return;
  const maxS = getExamMaxScore(state.activeExam).toFixed(1);
  const total = computeExamCurrentTotal(state.activeExam).toFixed(2);
  const label = state.activeExam.mode === "drill" ? "phiên Luyện Câu" : "đề thi thử";
  if (confirm(`Nộp ${label} ngay bây giờ? Điểm hiện tại của bạn là ${total} / ${maxS} điểm.`)) {
    finishExam(false);
  }
};

function buildTeacherFeedback(ex, totalScore, pmap) {
  const lines = [];
  const maxScore = getExamMaxScore(ex);
  const rList = ex.problemIds.map((pid, idx) => ({
    slot: ex.mode === "drill" && ex.drillSlot ? ex.drillSlot : idx + 1,
    weight: getProblemWeightInExam(ex, idx),
    prob: pmap[pid],
    res: ex.results[pid] || { bestScore: 0, passed: 0, total: 0, verdict: "" },
  }));

  // Case 1: Single-Slot Drill
  if (ex.mode === "drill" || rList.length === 1) {
    const item = rList[0];
    const ratio = item.weight > 0 ? item.res.bestScore / item.weight : 0;
    if (ratio >= 0.99) {
      lines.push(`- **Hoàn thành xuất sắc Câu ${item.slot} (${item.prob?.title || ""})**: Bạn đạt trọn vẹn **${item.res.bestScore.toFixed(2)}/${item.weight.toFixed(2)}đ** trong giới hạn thời gian mục tiêu! Phản xạ nhận diện và cài đặt ở vị trí câu này rất vững.`);
    } else if (ratio >= 0.5) {
      lines.push(`- **Đạt một phần test Câu ${item.slot} (${item.prob?.title || ""})**: Đạt **${item.res.bestScore.toFixed(2)}/${item.weight.toFixed(2)}đ**. Bạn đã đúng hướng thuật toán nhưng còn sót test biên, tràn \`long long\`, hoặc cắt nhánh chưa chặt dẫn tới TLE/WA.`);
    } else {
      lines.push(`- **Cần ôn kỹ lại Câu ${item.slot} (${item.prob?.title || ""})**: Đạt **${item.res.bestScore.toFixed(2)}/${item.weight.toFixed(2)}đ**. Hãy mở ngay tab **Hướng dẫn giải** và đối chiếu khung code tương ứng trong **Cheatsheet Mốc Biến thể [VT]**.`);
    }
    return lines.join("\n");
  }

  // Overall assessment on 10-point scale
  if (totalScore >= 8.5) {
    lines.push("- **Đánh giá tổng quan (Mức A / A+ · 8.5–10đ)**: Bạn làm chủ cực tốt cấu trúc đề! Nền tảng Câu 1–2 chắc chắn và xử lý gọn cả Quay lui/Nhánh cận lẫn Quy hoạch động.");
  } else if (totalScore >= 6.5) {
    lines.push("- **Đánh giá tổng quan (Mức B / B+ · 6.5–8.4đ)**: Bạn đã nắm chắc nhóm câu ăn điểm đầu đề và ăn được một phần câu phân loại, nhưng vẫn rơi điểm ở Câu 3 hoặc Câu 4.");
  } else if (totalScore >= 4.5) {
    lines.push("- **Đánh giá tổng quan (Mức C · 4.5–6.4đ)**: Bạn mới lấy được điểm ở 2 câu đầu (Mảng / Cộng dồn / 2 Con trỏ). Để bứt lên 7.5–9.0đ ở đề 4 bài (mỗi câu tới 2.5đ!), bạn cần luyện ngay khung `Try(k)` và DP cơ bản.");
  } else {
    lines.push("- **Đánh giá tổng quan (Cần báo động < 4.5đ)**: Với đề 4 bài (2.5đ/bài), mất điểm ở Câu 1–2 kéo tụt tổng điểm rất mạnh. Hãy ưu tiên củng cố Fast I/O, `long long`, Map, Prefix Sum và Cửa sổ trượt để khóa chặt 5.0 điểm đầu tiên trong 35–40 phút đầu.");
  }

  const slotRoleMidterm4 = {
    1: "Câu 1 — Khởi động Mảng / Đếm Map (~15p)",
    2: "Câu 2 — 2 Con trỏ / Prefix Sum / STL (~25p)",
    3: "Câu 3 — Quay lui & Nhánh cận (~35p)",
    4: "Câu 4 — Quy hoạch động & Tối ưu (~45p)",
  };
  const slotAdviceMidterm4 = {
    1: "Câu 1 trị giá tới 2.5đ và bắt buộc phải AC 100% trong 10–15 phút đầu; kiểm tra kỹ tràn số `long long` và biên `n = 1`.",
    2: "Kiểm tra xem bạn có vô tình dùng 2 vòng `for` gây TLE thay vì Mảng cộng dồn / Cửa sổ trượt / `priority_queue`, hoặc quên mốc `S[0] = 0`.",
    3: "Mở lại **Cheatsheet [VT] Mục 3–4 & 11**: rà soát điều kiện dừng, hoàn tác biến trạng thái (`vis`, `load`) sau lời gọi đệ quy và nhánh cắt cận dưới.",
    4: "Mở lại **Cheatsheet [VT] Mục 5–10**: xác định rõ trạng thái `dp[...]`, khởi tạo `-INF = -4e18` khi có số âm, và chiều duyệt trọng lượng `w` (giảm dần cho 0/1, tăng dần cho Unbounded).",
  };

  if (ex.track === "midterm" && rList.length === 4) {
    rList.forEach((it, i) => {
      const sNum = i + 1;
      const ratio = it.weight > 0 ? it.res.bestScore / it.weight : 0;
      const role = slotRoleMidterm4[sNum];
      if (ratio < 0.85) {
        lines.push(`- **${role} (${it.prob?.title || ""})**: Đạt **${it.res.bestScore.toFixed(2)}/${it.weight.toFixed(2)}đ**. ${slotAdviceMidterm4[sNum]}`);
      } else {
        lines.push(`- **${role} (${it.prob?.title || ""})**: Đạt **${it.res.bestScore.toFixed(2)}/${it.weight.toFixed(2)}đ** — xử lý trọn vẹn, đúng chiến thuật phân bổ giờ.`);
      }
    });
    return lines.join("\n");
  }

  // 5-problem Final Exam (or legacy 5-problem exam)
  rList.forEach((it, i) => {
    const ratio = it.weight > 0 ? it.res.bestScore / it.weight : 0;
    if (ratio < 0.8) {
      lines.push(`- **Câu ${i + 1} (${it.prob?.title || ""})**: Đạt **${it.res.bestScore.toFixed(2)}/${it.weight.toFixed(2)}đ** — hãy mở tab **Hướng dẫn giải** để xem phân tích độ phức tạp và code mẫu C++17.`);
    } else {
      lines.push(`- **Câu ${i + 1} (${it.prob?.title || ""})**: Đạt **${it.res.bestScore.toFixed(2)}/${it.weight.toFixed(2)}đ** — hoàn thành tốt.`);
    }
  });
  return lines.join("\n");
}

async function finishExam(autoTimeout = false) {
  const ex = state.activeExam;
  if (!ex) return;
  const pmap = getProblemMap();
  const endRefMs = ex.isPaused && ex.pausedAtMs ? ex.pausedAtMs : Date.now();
  const elapsedMs = Math.max(0, endRefMs - ex.startTimeMs - (ex.totalPausedMs || 0));
  const usedSec = Math.min(ex.durationSec, Math.max(1, Math.floor(elapsedMs / 1000)));
  const maxScore = getExamMaxScore(ex);
  const totalScore = Math.round(computeExamCurrentTotal(ex) * 100) / 100;
  const feedback = buildTeacherFeedback(ex, totalScore, pmap);
  const probDetails = ex.problemIds.map((pid, idx) => {
    const maxPts = getProblemWeightInExam(ex, idx);
    const r = ex.results[pid] || { bestScore: 0, passed: 0, total: 0, verdict: "", attempts: 0 };
    return {
      slot: ex.mode === "drill" && ex.drillSlot ? ex.drillSlot : idx + 1,
      id: pid,
      title: pmap[pid]?.title || pid,
      elo: pmap[pid]?.elo || 1200,
      topic: pmap[pid]?.topic || "",
      score: r.bestScore || 0,
      max_score: maxPts,
      passed: r.passed || 0,
      total: r.total || pmap[pid]?.test_count || 0,
      verdict: r.verdict || "Chưa nộp",
      attempts: r.attempts || 0,
    };
  });

  state.activeExam = null;
  saveActiveExam();
  if (state.examTimerInterval) clearInterval(state.examTimerInterval);
  const pill = document.getElementById("nav-exam-timer-pill");
  if (pill) pill.classList.add("hidden");
  renderArenaExamStrip();

  // Re-unlock guide in arena if a problem is open
  if (state.currentProblem) {
    const mindsetTabBtn = document.querySelector('#left-subtabs .sub-tab[data-ltab="mindset"]');
    const testsTabBtn = document.querySelector('#left-subtabs .sub-tab[data-ltab="tests"]');
    const theoryBtn = document.getElementById("btn-open-theory");
    if (mindsetTabBtn) mindsetTabBtn.innerHTML = "Hướng dẫn giải";
    if (testsTabBtn) testsTabBtn.classList.remove("hidden");
    if (theoryBtn) theoryBtn.classList.remove("hidden");
    drawGuideLadder();
  }

  const savedTrack = ex.mode === "drill" ? "midterm-drill" : ex.track;
  try {
    const saved = await apiPost("/api/exam/finish", {
      exam_id: ex.examId,
      title: ex.title,
      track: savedTrack,
      total_score: totalScore,
      duration_used_sec: usedSec,
      problems: probDetails,
      feedback,
    });
    if (saved.record) {
      saved.record.max_score = maxScore;
      state.bootstrap.exam_history = [saved.record, ...(state.bootstrap.exam_history || [])];
      state.lastFinishedExam = saved.record;
    }
  } catch (e) {
    state.lastFinishedExam = {
      title: ex.title,
      track: savedTrack,
      total_score: totalScore,
      max_score: maxScore,
      duration_used_sec: usedSec,
      problems: probDetails,
      feedback,
      created_at: "Vừa xong",
    };
  }

  if (autoTimeout) {
    const mins = Math.round(ex.durationSec / 60);
    alert(`Đã hết ${mins} phút làm bài! Hệ thống tự động thu bài và mở khóa lời giải chi tiết.`);
  }
  switchView("exam");
  renderExamView();
}

window.viewExamHistoryRecord = function (idx) {
  const rec = state.bootstrap?.exam_history?.[idx];
  if (!rec) return;
  state.lastFinishedExam = rec;
  renderExamView();
  document.getElementById("exam-root")?.scrollIntoView({ behavior: "smooth", block: "start" });
};

function inferRecordMaxScore(rec) {
  if (typeof rec?.max_score === "number" && rec.max_score > 0) return rec.max_score;
  const probs = rec?.problems || [];
  if (probs.length === 1 && rec?.track === "midterm-drill") return probs[0]?.max_score || 2.5;
  const sumMax = probs.reduce((acc, it) => acc + (typeof it.max_score === "number" ? it.max_score : 0), 0);
  return sumMax > 0 ? Math.round(sumMax * 100) / 100 : 10.0;
}

function renderExamView() {
  const root = document.getElementById("exam-root");
  if (!root || !state.bootstrap) return;
  const pmap = getProblemMap();
  const mockData = state.bootstrap.mock_exams || {};
  const rules = mockData.exam_rules || {};
  const presets = mockData.presets || [];
  const history = state.bootstrap.exam_history || [];

  // 1. Active Exam / Slot Drill Banner
  let activeHtml = "";
  if (state.activeExam) {
    const ex = state.activeExam;
    const remSec = getExamRemainingSec(ex);
    const maxScore = getExamMaxScore(ex);
    const totalScore = computeExamCurrentTotal(ex).toFixed(2);
    const urgentSec = ex.mode === "drill" ? 180 : 600;
    const activeSlotList = ex.track === "final" ? (rules.final_slots || rules.slots || []) : (rules.slots || []);
    const rowsHtml = ex.problemIds
      .map((pid, idx) => {
        const p = pmap[pid] || { id: pid, title: pid, elo: 1200, topic: "" };
        const w = getProblemWeightInExam(ex, idx);
        const r = ex.results[pid] || { bestScore: 0, passed: 0, total: p.test_count || 0, verdict: "", attempts: 0 };
        const dispSlot = ex.mode === "drill" && ex.drillSlot ? ex.drillSlot : idx + 1;
        const slotMeta = activeSlotList[dispSlot - 1] || { label: `Câu ${dispSlot}` };
        const vBadge = r.verdict
          ? `<span class="badge verdict-${esc(r.verdict)}">${esc(r.verdict)} (${r.passed}/${r.total})</span>`
          : `<span class="muted">Chưa nộp</span>`;
        return `
          <tr>
            <td><strong>Câu ${dispSlot}</strong><div class="muted small">${esc((slotMeta.label.split("·")[1] || "").replace(/\(.*?\)/, "").trim())}</div></td>
            <td>
              <div style="font-weight:600;cursor:pointer;" onclick="openProblem('${pid}')">${esc(p.title)}</div>
              <div class="muted small"><code>${esc(pid)}</code> · ${p.time_limit_ms || 1000} ms</div>
            </td>
            <td><span class="badge badge-elo">Elo ${p.elo || 1200}</span></td>
            <td>${vBadge}</td>
            <td><strong>${(r.bestScore || 0).toFixed(2)} / ${w.toFixed(2)}</strong></td>
            <td style="text-align:right;"><button class="btn btn-sm btn-primary" onclick="openProblem('${pid}')">Làm Câu ${dispSlot} →</button></td>
          </tr>`;
      })
      .join("");

    const activeBadge = ex.mode === "drill"
      ? `<span class="badge badge-slot">⚡ Đang Luyện tập trung Câu ${ex.drillSlot || 1}</span>`
      : `<span class="badge ${ex.track === "midterm" ? "badge-midterm" : "badge-final"}">${ex.track === "midterm" ? `Đang thi Giữa kỳ (${ex.problemIds.length} bài · Không Graph)` : `Đang thi Cuối kỳ (${ex.problemIds.length} bài)`}</span>`;

    activeHtml = `
      <div class="surface hero-card" style="border-color:var(--amber-border);margin-bottom:18px;">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:12px;">
          <div>
            ${activeBadge}
            <h2 style="margin:6px 0 4px;">${esc(ex.title)}</h2>
            <p class="muted small-prose" style="margin:0;">${esc(ex.teacherIntro)}</p>
          </div>
          <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;">
            <div style="text-align:right;">
              <div class="muted small">Điểm hiện tại</div>
              <strong style="font-size:18px;">${totalScore} / ${maxScore.toFixed(1)}</strong>
            </div>
            <div class="exam-timer-big js-exam-timer ${!ex.isPaused && remSec <= urgentSec ? "urgent" : ""} ${ex.isPaused ? "paused" : ""}">${ex.isPaused ? `⏸ ${formatMMSS(remSec)}` : formatMMSS(remSec)}</div>
            <button class="btn ${ex.isPaused ? "btn-secondary" : "btn-ghost"}" onclick="togglePauseExam()">${ex.isPaused ? "▶ Tiếp tục" : "⏸ Tạm dừng"}</button>
            <button class="btn btn-primary" onclick="confirmFinishExam()">Nộp &amp; Kết thúc</button>
          </div>
        </div>
        <div class="problem-table-wrap" style="margin-top:14px;">
          <table class="problem-table">
            <thead>
              <tr>
                <th>Vị trí</th>
                <th>Đề bài</th>
                <th>Mức Elo</th>
                <th>Trạng thái chấm</th>
                <th>Điểm</th>
                <th style="text-align:right;">Vào phòng code</th>
              </tr>
            </thead>
            <tbody>${rowsHtml}</tbody>
          </table>
        </div>
      </div>`;
  }

  // 2. Post-Exam Review Card if just finished or viewing history
  let reviewHtml = "";
  if (state.lastFinishedExam) {
    const rec = state.lastFinishedExam;
    const recMax = inferRecordMaxScore(rec);
    const recProbs = rec.problems || [];
    const fallbackPerProb = recProbs.length ? Math.round((recMax / recProbs.length) * 100) / 100 : 2.5;
    const mins = Math.max(1, Math.round((rec.duration_used_sec || 0) / 60));
    const probRows = recProbs
      .map((item, idx) => {
        const p = pmap[item.id] || item;
        const itemMax = typeof item.max_score === "number" ? item.max_score : fallbackPerProb;
        const vCls = item.verdict === "AC" ? "verdict-AC" : item.score > 0 ? "verdict-TLE" : "verdict-WA";
        return `
          <tr>
            <td><strong>Câu ${item.slot || idx + 1}</strong></td>
            <td>
              <div style="font-weight:600;cursor:pointer;" onclick="openProblem('${item.id}')">${esc(item.title)}</div>
              <div class="muted small">${esc(TOPIC_LABELS[p.topic] || item.topic || "")}</div>
            </td>
            <td><span class="badge badge-elo">Elo ${item.elo || p.elo || 1200}</span></td>
            <td><span class="badge ${vCls}">${esc(item.verdict)} (${item.passed}/${item.total})</span></td>
            <td><strong>${Number(item.score || 0).toFixed(2)} / ${Number(itemMax).toFixed(2)}</strong></td>
            <td style="text-align:right;">
              <button class="btn btn-sm btn-ghost" onclick="openProblem('${item.id}')">Xem Hướng dẫn &amp; Code mẫu →</button>
            </td>
          </tr>`;
      })
      .join("");

    reviewHtml = `
      <div class="surface hero-card" style="border-color:var(--green-border);margin-bottom:18px;">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;">
          <div>
            <span class="badge verdict-AC">Kết quả &amp; Nhận xét Chiến thuật</span>
            <h2 style="margin:6px 0 2px;">${esc(rec.title)} — Đạt ${Number(rec.total_score).toFixed(2)} / ${recMax.toFixed(1)} điểm</h2>
            <div class="muted small">Thời gian làm bài: ${mins} phút · Ngày nộp: ${esc(rec.created_at || "")}</div>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button class="btn btn-sm btn-secondary" onclick="openTheoryChapter('vt_cheatsheet')">Mở Cheatsheet [VT] đối chiếu</button>
            <button class="btn btn-sm btn-ghost" onclick="state.lastFinishedExam = null; renderExamView();">Đóng bảng kết quả</button>
          </div>
        </div>
        <div class="callout callout-tip" style="margin-top:12px;">
          <h4>Nhận xét &amp; Hướng khắc phục sau bài làm</h4>
          <div class="prose">${renderProse(rec.feedback)}</div>
        </div>
        <div class="problem-table-wrap" style="margin-top:12px;">
          <table class="problem-table">
            <thead>
              <tr>
                <th>Câu</th>
                <th>Bài toán &amp; Dạng bài</th>
                <th>Elo</th>
                <th>Kết quả</th>
                <th>Điểm</th>
                <th style="text-align:right;">Chữa bài (Đã mở khóa lời giải)</th>
              </tr>
            </thead>
            <tbody>${probRows}</tbody>
          </table>
        </div>
      </div>`;
  }

  // 3. Exam selection, Archetype & Slot Drill
  const midtermPresetsCount = presets.filter((p) => p.track === "midterm").length;
  const finalPresetsCount = presets.filter((p) => p.track === "final").length;
  const filteredPresets = presets.filter((p) => state.examFilterTrack === "all" || p.track === state.examFilterTrack);
  const showingFinalSlots = state.examFilterTrack === "final";
  const displaySlots = showingFinalSlots ? (rules.final_slots || rules.slots || []) : (rules.slots || []);

  const slotsHtml = displaySlots
    .map(
      (s) => `
      <div class="exam-slot-card">
        <div>
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
            <span class="badge badge-elo">Elo ${esc(s.elo_range)}</span>
            <span class="muted small">~${s.target_minutes} phút</span>
          </div>
          <h4>${esc(s.label)}</h4>
          <div class="muted small">${esc(s.desc)}</div>
        </div>
        ${!showingFinalSlots ? `
        <button class="btn btn-sm btn-ghost slot-drill-btn" onclick="startSlotDrill(${s.slot}, ${s.target_minutes})" title="Bốc 1 bài ngẫu nhiên thuộc Câu ${s.slot} và bấm giờ ${s.target_minutes} phút (khóa gợi ý)">
          ⚡ Luyện riêng Câu ${s.slot} (${s.target_minutes}p)
        </button>` : ""}
      </div>`
    )
    .join("");

  const presetsHtml = filteredPresets
    .map((pr) => {
      const ws = Array.isArray(pr.weights) && pr.weights.length === pr.problems.length
        ? pr.weights
        : defaultWeightsFor(pr.problems, "exam");
      const probList = pr.problems
        .map((pid, idx) => {
          const p = pmap[pid];
          if (!p) return "";
          const w = ws[idx] || 2.5;
          return `<div class="small" style="display:flex;justify-content:space-between;gap:8px;padding:4px 0;border-bottom:1px dashed var(--border-subtle);">
            <span><strong>Câu ${idx + 1} (${w}đ):</strong> ${esc(p.title)}</span>
            <span class="muted mono-meta">Elo ${p.elo || 1200}</span>
          </div>`;
        })
        .join("");

      const kindBadge = pr.track === "midterm"
        ? `<span class="badge badge-midterm">${pr.is_real_exam ? "Đề Giữa kỳ Thật · 4 bài" : "Đề Dự đoán 2026.1 · 4 bài"}</span>`
        : `<span class="badge badge-final">Cuối kỳ · 5 bài</span>`;

      return `
        <div class="exam-preset-card">
          <div>
            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;flex-wrap:wrap;">
              ${kindBadge}
              <span class="badge badge-elo">Elo TB ~${pr.avg_elo}</span>
            </div>
            <h3 style="margin:0 0 6px;font-size:15.5px;">${esc(pr.title)}</h3>
            <p class="muted small" style="margin:0 0 10px;">${esc(pr.teacher_intro)}</p>
            <div style="margin-bottom:14px;">${probList}</div>
          </div>
          <button class="btn btn-primary" style="width:100%;justify-content:center;" onclick="startPresetExam('${pr.id}')">Bắt đầu làm đề này (120 phút)</button>
        </div>`;
    })
    .join("");

  const historyRows = history.length
    ? history
        .map((h, idx) => {
          const hMax = inferRecordMaxScore(h);
          const badgeHtml = h.track === "midterm-drill"
            ? `<span class="badge badge-slot">Slot Drill</span>`
            : `<span class="badge ${h.track === "midterm" ? "badge-midterm" : "badge-final"}">${h.track === "midterm" ? "Giữa kỳ" : "Cuối kỳ"}</span>`;
          return `
        <tr>
          <td>${badgeHtml}</td>
          <td><strong>${esc(h.title)}</strong></td>
          <td><strong style="color:var(--green);">${Number(h.total_score).toFixed(2)} / ${hMax.toFixed(1)}</strong></td>
          <td>${Math.max(1, Math.round((h.duration_used_sec || 0) / 60))} phút</td>
          <td class="muted small">${esc(h.created_at)}</td>
          <td style="text-align:right;"><button class="btn btn-sm btn-ghost" onclick="viewExamHistoryRecord(${idx})">Xem nhận xét &amp; Chữa bài</button></td>
        </tr>`;
        })
        .join("")
    : `<tr><td colspan="6" class="muted center-empty">Bạn chưa hoàn thành phiên thi thử nào. Hãy chọn một đề 4 bài bên dưới, bấm Sinh đề ngẫu nhiên, hoặc bấm ⚡ Luyện riêng từng Câu!</td></tr>`;

  root.innerHTML = `
    ${activeHtml}
    ${reviewHtml}
    <div class="surface hero-card">
      <div class="hero-head">
        <div class="hero-title-wrap">
          <div class="eyebrow">Cấu trúc Mới · Giữa kỳ 4 Bài (2.5đ × 4) &amp; Cuối kỳ 5 Bài (2.0đ × 5) · 120 Phút</div>
          <h1>Phòng Thi thử &amp; Luyện Tốc độ từng Câu (Slot Drill)</h1>
          <p class="muted prose-lead">Đề Giữa kỳ chuẩn gồm đúng <strong>4 bài làm trong 120 phút</strong> (mặc định <strong>2.50 điểm/bài</strong>, chấm thành phần theo tỷ lệ test case đúng, tuyệt đối không có Đồ thị Chương 5): <strong>Câu 1</strong> Mảng/Map (~15p) → <strong>Câu 2</strong> 2 Con trỏ/Prefix/STL (~25p) → <strong>Câu 3</strong> Quay lui &amp; Nhánh cận (~35p) → <strong>Câu 4</strong> Quy hoạch động &amp; Tối ưu (~45p). Bạn cũng có thể bấm <strong>⚡ Luyện riêng từng Câu</strong> ngay trên 4 thẻ dưới đây!</p>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <button class="btn btn-primary" onclick="startRandomExam('midterm')">🎲 Sinh đề Giữa kỳ 4 bài (Không Graph)</button>
          <button class="btn btn-secondary" onclick="startRandomExam('final')">🎲 Sinh đề Cuối kỳ 5 bài</button>
        </div>
      </div>

      <div class="exam-random-config">
        <div class="exam-random-group">
          <span class="muted small" style="font-weight:600;">Mức độ:</span>
          <div class="track-pills">
            <button class="filter-pill ${state.examRandomLevel === "easy" ? "active" : ""}" onclick="state.examRandomLevel='easy'; renderExamView();">Dễ (Làm quen)</button>
            <button class="filter-pill ${state.examRandomLevel === "standard" ? "active" : ""}" onclick="state.examRandomLevel='standard'; renderExamView();">Chuẩn thi thật</button>
            <button class="filter-pill ${state.examRandomLevel === "hard" ? "active" : ""}" onclick="state.examRandomLevel='hard'; renderExamView();">Khó (Săn 9–10đ)</button>
            <button class="filter-pill ${state.examRandomLevel === "custom" ? "active" : ""}" onclick="state.examRandomLevel='custom'; renderExamView();">Tùy chỉnh Elo</button>
          </div>
        </div>
        <div class="exam-random-group">
          <span class="muted small" style="font-weight:600;">Khuôn đề GK:</span>
          <div class="track-pills">
            <button class="filter-pill ${state.examArchetype === "standard_2025" ? "active" : ""}" onclick="state.examArchetype='standard_2025'; renderExamView();" title="Câu 1 Mảng/Map -> Câu 2 2 Con trỏ/Prefix/STL -> Câu 3 Quay lui/Nhánh cận -> Câu 4 Quy hoạch động">Khuôn chuẩn GK 2025.1 (C3 Quay lui · C4 DP)</button>
            <button class="filter-pill ${state.examArchetype === "variant_mix" ? "active" : ""}" onclick="state.examArchetype='variant_mix'; renderExamView();" title="Mở rộng thêm Tham lam, Chia để trị, Chặt nhị phân và CVRP vào Câu 2 & Câu 4 giống các đề 2020.1, 2022.2, 2023">Khuôn Biến thể (Có Tham lam / D&amp;C / VRP)</button>
          </div>
        </div>
        ${state.examRandomLevel === "custom" ? `
        <div class="exam-elo-inputs">
          <label class="small muted">Elo min
            <input type="number" class="exam-elo-input" min="600" max="2400" step="50" value="${Number(state.examCustomEloMin) || 1100}" onchange="state.examCustomEloMin=Number(this.value)||1100;" />
          </label>
          <label class="small muted">Elo max
            <input type="number" class="exam-elo-input" min="600" max="2400" step="50" value="${Number(state.examCustomEloMax) || 1400}" onchange="state.examCustomEloMax=Number(this.value)||1400;" />
          </label>
        </div>` : ""}
        <div class="exam-random-checks">
          <label class="exam-check-label">
            <input type="checkbox" ${state.examAvoidSolved ? "checked" : ""} onchange="state.examAvoidSolved=this.checked;" />
            <span>Ưu tiên bài chưa AC</span>
          </label>
          <label class="exam-check-label">
            <input type="checkbox" ${state.examAvoidRecent ? "checked" : ""} onchange="state.examAvoidRecent=this.checked;" />
            <span>Tránh lặp bài vừa thi</span>
          </label>
        </div>
      </div>

      <div class="exam-slot-grid">${slotsHtml}</div>

      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;margin-top:20px;">
        <h3 style="margin:0;">Bộ Đề Thật 4 Bài các năm (2020–2025) &amp; Đề Dự đoán 2026.1</h3>
        <div class="track-pills">
          <button class="filter-pill ${state.examFilterTrack === "midterm" ? "active" : ""}" onclick="state.examFilterTrack='midterm'; renderExamView();">Đề Giữa kỳ 4 bài (${midtermPresetsCount} đề · 8 Đề Thật + 4 Dự đoán)</button>
          <button class="filter-pill ${state.examFilterTrack === "final" ? "active" : ""}" onclick="state.examFilterTrack='final'; renderExamView();">Đề Cuối kỳ 5 bài (${finalPresetsCount} đề)</button>
          <button class="filter-pill ${state.examFilterTrack === "all" ? "active" : ""}" onclick="state.examFilterTrack='all'; renderExamView();">Tất cả (${presets.length} đề)</button>
        </div>
      </div>
      <div class="exam-presets-grid">${presetsHtml}</div>
    </div>

    <div class="surface hero-card" style="margin-top:18px;">
      <h3 style="margin:0 0 12px;">Lịch sử Thi thử &amp; Luyện Câu (Slot Drill)</h3>
      <div class="problem-table-wrap">
        <table class="problem-table">
          <thead>
            <tr>
              <th>Chế độ</th>
              <th>Tên đề / Phiên luyện</th>
              <th>Điểm đạt được</th>
              <th>Thời gian làm</th>
              <th>Thời điểm nộp</th>
              <th style="text-align:right;">Chi tiết</th>
            </tr>
          </thead>
          <tbody>${historyRows}</tbody>
        </table>
      </div>
    </div>
  `;
}

async function boot() {
  initEditor();
  bindEvents();
  state.bootstrap = await apiGet("/api/bootstrap");
  applyTheme(state.bootstrap.settings?.theme || "dark");
  restoreActiveExam();
  updateTopStats();
  renderRoadmap();
  renderTheorySidebar();
  renderTheoryContent();
  renderProblemBankFilters();
  renderProblemTable();
  renderExamView();

  // Preload Day 1 first problem cleanly in Arena background
  const firstPid = state.bootstrap.roadmap.days[0]?.problems[0];
  if (firstPid) {
    // Load metadata without leaving roadmap view
    const prob = await apiGet(`/api/problem/${encodeURIComponent(firstPid)}`);
    state.currentProblem = prob;
  }
}

boot().catch((err) => {
  console.error("Boot failed:", err);
  alert("Không thể kết nối server local: " + err.message);
});
