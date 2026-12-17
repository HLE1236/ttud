const finalDays = [
  {
    title: "STL, tổng đoạn và hai con trỏ", minutes: 150,
    patterns: ["freq-map-set", "prefix-sum-1d-2d", "two-pointers"],
    required: ["gk-equal-pairs", "hs-sim-prefix-sum-1d", "hs-sum-pair-equal-m"],
    extra: ["hs-sim-prefix-sum-2d"],
    note: "Đếm cặp bằng ans += freq[x]++ trước khi thêm x. Tổng [l,r] = S[r] − S[l−1]. Với mảng đã sắp, tổng nhỏ thì tăng l, tổng lớn thì giảm r. Dùng long long.",
    cost: "Tổng đoạn O(n + q) · Hai con trỏ sau sắp xếp O(n log n)", face: "B"
  },
  {
    title: "Quay lui và sinh tổ hợp", minutes: 150,
    patterns: ["binary-subset", "comb-partition"],
    required: ["hs-binary-no-11", "hustack-luonghvd-gen_c_k_n", "gk-subset-sum-ab"],
    extra: ["gk-k-comb-sum-m"],
    note: "Chọn → đánh dấu → Try(i+1) → hoàn tác. Chọn k số tăng dần, thử x từ last+1 đến n−k+i (i từ 1). Chỉ cắt khi tổng vượt B nếu các số còn lại không âm.",
    cost: "Tập con O(2ⁿ) · In tổ hợp O(k × C(n,k))", face: "A"
  },
  {
    title: "Nhánh cận, phân công và hành trình", minutes: 180,
    patterns: ["group-partition", "bnb-routing"],
    required: ["hustack-luonghvd-bca", "hs-cbus"],
    extra: ["hs-tsp", "hustack-luonghvd-taxi"],
    note: "BCA thử giáo viên đủ điều kiện, loại xung đột, hoàn tác tải. CBUS chỉ trả khách đã đón. Cắt nếu cost + số cạnh còn lại × cMin ≥ best. Tính cả cạnh về kho.",
    cost: "Duyệt hoán vị có thể tới O(n!) · BCA tối đa mⁿ cách gán", face: "A"
  },
  {
    title: "DP một chiều và trạng thái", minutes: 150,
    patterns: ["dp-1d", "dp-state"],
    required: ["gk-climbing-stairs", "gk-no-2-adjacent", "hustack-luonghvd-max_sbuseq"],
    extra: ["hs-max-even-subseq"],
    note: "Không kề nhau dùng f[i] = max(f[i−1], f[i−2]+a[i]). Đoạn liên tiếp dùng end = max(a[i], end+a[i]). Khởi tạo bằng a[0] để xử lý dãy toàn âm.",
    cost: "O(n) thời gian · O(1) bộ nhớ nếu chỉ cần hai trạng thái gần nhất", face: "A"
  },
  {
    title: "Ba lô, đổi tiền và lưới", minutes: 150,
    patterns: ["dp-knapsack", "dp-grid"],
    required: ["hs-coin-exchange-dp", "gk-grid-paths-obstacles", "gk-supermarket-knapsack"],
    extra: ["ck-otp-dice-sum"],
    note: "Ba lô 0/1 duyệt sức chứa giảm, dùng lại vật thì duyệt tăng. Đổi tiền đặt f[0]=0, còn lại INF. Lưới đếm đường cộng từ trên và trái, ô bị chặn gán 0.",
    cost: "Ba lô O(nW) · Lưới O(mn)", face: "A"
  },
  {
    title: "LIS, LCS và xâu đối xứng", minutes: 180,
    patterns: ["dp-subseq", "dp-strings", "dp-state"],
    required: ["hs-longest-inc-subseq", "hs-lcs", "ck-longest-palindrome-subseq"],
    extra: ["ck-interleaving-strings"],
    note: "LIS tăng ngặt dùng lower_bound. LCS khớp thì lấy chéo + 1, khác thì max trên/trái. LPS đặt f[i][i]=1, duyệt đoạn ngắn trước, hai đầu bằng nhau lấy 2 + phần giữa.",
    cost: "LIS O(n log n) · LCS O(mn) · LPS O(n²)", face: "A"
  },
  {
    title: "BFS, DFS và đường đi trên lưới", minutes: 150,
    patterns: ["bfs-dfs-components"],
    required: ["hs-connected-component", "hustack-luonghvd-maze", "hs-check-bipartite"],
    extra: ["hs-dfs-lex"],
    note: "Vô hướng thêm cạnh hai chiều. BFS đánh dấu ngay khi đưa vào queue. Duyệt mọi đỉnh chưa thăm để đếm thành phần. Tô màu bằng color[v]=1−color[u], kiểm tra cạnh cùng màu.",
    cost: "O(V + E) với danh sách kề · Lưới O(mn)", face: "B"
  },
  {
    title: "Dijkstra, DSU và Kruskal", minutes: 150,
    patterns: ["dijkstra-dag-shortest", "kruskal-mst-dsu"],
    required: ["hs-shortest-path-dijkstra", "hs-mst-kruskal"],
    extra: ["ck-delivery-dijkstra", "ck-urban-mst"],
    note: "Đường ngắn nhất với trọng số không âm dùng min-heap, bỏ bản ghi d ≠ dist[u]. Cây khung sắp cạnh tăng, chỉ lấy khi find(u) ≠ find(v). Kiểm tra đủ n−1 cạnh.",
    cost: "Dijkstra O((V+E) log V) · Kruskal O(E log E)", face: "B"
  },
  {
    title: "Thứ tự topo, DAG và DP trên cây", minutes: 180,
    patterns: ["topo-project", "tree-dfs-dp"],
    required: ["hs-make-span-schedule", "hs-max-independent-set-tree"],
    extra: ["hs-longest-path-dag", "hustack-luonghvd-trungtamdieuphoi-luonghvd"],
    note: "Topo đưa đỉnh bậc vào 0 vào queue. Với u→v cập nhật finish[v]=max(finish[v],finish[u]+d[v]). Trên cây, chọn u thì bỏ các con, bỏ u thì mỗi con lấy phương án tốt hơn.",
    cost: "Topo O(V+E) · DP cây O(n)", face: "B"
  },
  {
    title: "Luyện đề theo dạng và chữa bài", minutes: 180,
    patterns: ["binary-subset", "dp-knapsack", "kruskal-mst-dsu"],
    required: ["ck-min-vertex-cover", "ck-rod-cutting", "ck-border-comm"],
    extra: ["ck-max-simple-path"],
    note: "Đọc giới hạn trước khi code. n nhỏ thử tập con, trạng thái lặp dùng DP. Kiểm tra n=1, số âm, tràn số và đồ thị rời rạc. Tự viết lại một bài từng dùng gợi ý.",
    cost: "Duyệt tập đỉnh O(2ⁿ × (n+m)) · Cắt thanh O(n²)", face: "B"
  }
];

const topoProject = {
  name: "Lập lịch dự án bằng thứ tự topo",
  when: ["Công việc có thời lượng riêng và chỉ bắt đầu khi mọi việc trước nó đã xong."],
  idea: "Hai nhánh độc lập chạy song song. Thời điểm bắt đầu sớm nhất là thời điểm muộn nhất trong các việc phải hoàn thành trước.",
  trace: {
    title: "Ba việc có thời lượng 3, 5, 2",
    input: "1 → 3, 2 → 3",
    headers: ["Xử lý", "Bậc vào của 3", "Kết thúc sớm nhất của 3", "Hàng đợi"],
    rows: [["Khởi tạo", "2", "2", "1, 2"], ["1", "1", "max(2, 3+2) = 5", "2"],
      ["2", "0", "max(5, 5+2) = 7", "3"], ["3", "0", "7", "Rỗng"]]
  },
  steps: ["Đếm bậc vào, xếp các việc không có tiền nhiệm vào hàng đợi.",
    "Cập nhật thời gian trước khi giảm bậc. Đưa v vào hàng đợi khi bậc về 0."],
  template_cpp: `// Đỉnh 1..n, adj[u] chứa các việc kế tiếp, deg là bậc vào.
vector<long long> finish(d.begin(), d.end());
queue<int> q;
for (int u = 1; u <= n; ++u)
    if (deg[u] == 0) q.push(u);
int seen = 0;
long long answer = 0;
while (!q.empty()) {
    int u = q.front();
    q.pop();
    ++seen;
    answer = max(answer, finish[u]);
    for (int v : adj[u]) {
        finish[v] = max(finish[v], finish[u] + d[v]);
        if (--deg[v] == 0) q.push(v);
    }
}
// Nếu seen < n thì có chu trình, cần xem quy ước của đề.`,
  pitfalls: ["Cộng tất cả thời lượng sẽ tính trùng thời gian chạy song song.", "Duyệt thiếu đỉnh khi chỉ khởi tạo hàng đợi từ đỉnh 1."]
};

const finalIds = new Set(finalDays.flatMap(day => [...day.required, ...day.extra]));
let practiceProgress = {};
let practiceSave = Promise.resolve();
let practiceDay = 0;
let trainingPid = null;

function initFinalPractice() {
  try { practiceProgress = JSON.parse(state.bootstrap.settings.final10_progress || "{}") || {}; }
  catch { practiceProgress = {}; }
  const saved = localStorage.getItem("ttud_roadmap_mode");
  if (["final10", "14stages"].includes(saved)) state.roadmapMode = saved;
  document.querySelectorAll("[data-rmode]").forEach(button =>
    button.classList.toggle("active", button.dataset.rmode === state.roadmapMode));
  practiceDay = finalDays[practiceProgress.day] ? Number(practiceProgress.day) : 0;
}

function savePractice() {
  const value = JSON.stringify(practiceProgress);
  practiceSave = practiceSave.then(async () => {
    const response = await apiPost("/api/settings", {key: "final10_progress", value});
    if (!response.ok) throw new Error(response.error);
  }).catch(() => alert("Chưa lưu được tiến độ. Kiểm tra kết nối tới máy chủ."));
}

function markPracticeHint() {
  if (!trainingPid) return;
  const item = practiceProgress[trainingPid];
  if (!item || item.solved || item.hint) return;
  item.hint = true;
  savePractice();
}

function recordPracticeResult(pid, verdict) {
  const item = practiceProgress[pid];
  if (!item || !item.submitted) return;
  if (verdict === "AC") {
    item.solved = true;
    item.hint = item.submitted === "hint";
  }
  delete item.submitted;
  savePractice();
}

async function trainProblem(pid, reset = false) {
  if (state.activeExam) return alert("Hãy kết thúc phiên thi trước khi tự luyện.");
  if (pendingFor(pid)) return showJudgeNotice(pid, "Đang chấm...");
  if (reset && !confirm("Làm lại từ đầu và thay bản nháp tự luyện của bài này?")) return;
  if (reset) localStorage.removeItem("ttud_training_" + pid);
  if (reset || !practiceProgress[pid]) practiceProgress[pid] = {};
  savePractice();
  await openProblem(pid, true);
}

function lessonPanel(pattern, map) {
  const list = items => (items || []).map(x => "<li>" + fmtInlineRich(x, map) + "</li>").join("");
  return `<details class="lesson-panel">
    <summary>${esc(pattern.name)}</summary>
    <div class="prose">
      <h4>Nhận dạng</h4><ul>${list(pattern.when)}</ul>
      ${renderProse(pattern.idea)}
      ${renderTraceTable(pattern.trace)}
      <h4>Từ ý tưởng đến C++17</h4><ol>${list(pattern.steps)}</ol>
      <pre class="code-box">${esc(pattern.template_cpp)}</pre>
      <h4>Lỗi cần tránh</h4><ul>${list(pattern.pitfalls)}</ul>
    </div></details>`;
}

function renderFinalPractice() {
  const map = getProblemMap();
  const patterns = new Map(state.bootstrap.theory.chapters.flatMap(c =>
    (c.lesson?.patterns || []).map(pattern => [pattern.id, pattern])));
  patterns.set("topo-project", topoProject);
  const solved = pid => practiceProgress[pid]?.solved;
  const done = finalDays.filter(day => day.required.every(solved)).length;
  const required = finalDays.flatMap(day => day.required);
  const independent = required.filter(pid => solved(pid) && !practiceProgress[pid].hint).length;
  const review = [...finalIds].filter(pid => practiceProgress[pid]?.hint);
  const summary = document.getElementById("roadmap-summary");
  summary.innerHTML = [["Buổi hoàn thành", done + " / 10"], ["Bài bắt buộc đã AC", required.filter(solved).length + " / " + required.length],
    ["Tự giải bài bắt buộc", independent], ["Cần luyện lại", review.length]].map(([label, value]) =>
    `<div class="sum-box"><div class="sum-box-label">${label}</div><div class="sum-box-val">${value}</div></div>`).join("");
  function row(pid) {
    const item = practiceProgress[pid];
    const status = pendingFor(pid) ? "Đang chấm..." : !item ? "Chưa học" : !item.solved ? "Đang học" : item.hint ? "AC có gợi ý" : "Tự giải";
    return `<div class="training-row"><button class="btn-link" onclick="trainProblem('${pid}')">${esc(map[pid].title)}</button>
      <span class="muted small">${status}</span>
      ${item ? `<button class="btn btn-ghost btn-sm" onclick="trainProblem('${pid}',true)">Làm lại</button>` : ""}</div>`;
  }
  const opened = [...document.querySelectorAll(".final-plan details[open]")].map(el => el.querySelector("summary").textContent);
  const day = finalDays[practiceDay];
  const sheet = ["A", "B"].map(face => `<section><h3>Mặt ${face}</h3>${finalDays.filter(d => d.face === face)
    .map(d => `<h4>${esc(d.title)}</h4><p>${esc(d.note)}</p>`).join("")}</section>`).join("");
  const next = day.required.find(pid => !solved(pid));
  document.getElementById("roadmap-days").innerHTML = `
    <section class="surface final-plan">
      <nav aria-label="Buổi học">${finalDays.map((d, i) => `<button class="filter-pill ${i === practiceDay ? "active" : ""}" onclick="selectPracticeDay(${i})" title="${esc(d.title)}">Buổi ${i+1}${d.required.every(solved) ? " ✓" : ""}</button>`).join("")}</nav>
      <h2>${practiceDay+1}. ${esc(day.title)}</h2>
      <p class="muted">${day.minutes} phút · Học ${day.minutes === 150 ? "45" : "55"} phút · Tự code ${day.minutes === 150 ? "90" : "105"} phút · Tổng kết ${day.minutes === 150 ? "15" : "20"} phút</p>
      ${state.activeExam ? "<p>Đang thi thử. Kết thúc phiên thi để tiếp tục học.</p>" : `
      ${day.patterns.map(id => lessonPanel(patterns.get(id), map)).join("")}
      <p class="small">${esc(day.cost)}</p>
      <h3>Tự luyện · AC tất cả bài bắt buộc để hoàn thành buổi</h3>
      ${day.required.map(row).join("")}
      <h4>Nâng cao</h4>${day.extra.map(row).join("")}
      <div class="callout callout-tip"><strong>Ghi vào A4 · Mặt ${day.face}</strong><p>${esc(day.note)}</p></div>
      ${next ? `<button class="btn btn-primary" onclick="trainProblem('${next}')">Tiếp tục luyện</button>` :
        practiceDay < 9 ? `<button class="btn btn-primary" onclick="selectPracticeDay(${practiceDay+1})">Sang buổi tiếp theo</button>` : ""}
      ${review.length ? `<details><summary>Luyện lại bài từng xem gợi ý (${review.length})</summary>${review.map(row).join("")}</details>` : ""}
      <details><summary>Nội dung chép tay A4 hai mặt</summary><div class="sheet-grid">${sheet}</div></details>`}
    </section>`;
  for (const panel of document.querySelectorAll(".final-plan details")) {
    panel.open = opened.includes(panel.querySelector("summary").textContent);
  }
}

function selectPracticeDay(index) {
  practiceDay = index;
  practiceProgress.day = index;
  savePractice();
  renderFinalPractice();
}

function contestGuideSteps(prob) {
  return (prob.hints || []).map((hint, i) => ({
    title: ["Nhận dạng", "Cách triển khai", "Tự kiểm tra"][i],
    html: renderProse(hint)
  }));
}
