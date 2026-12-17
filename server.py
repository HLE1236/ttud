import os
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import re
import sys
import json
import glob
import gzip
import time
import random
import shutil
import socket
import sqlite3
import tempfile
import mimetypes
import subprocess
from datetime import datetime
from functools import lru_cache
from urllib.parse import urlparse, parse_qs
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import debugger
import luonghvd_checkers

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
PROBLEMS_DIR = os.path.join(DATA_DIR, "problems")
TRAINING_CONTEST_FILE = os.path.join(DATA_DIR, "ProgrammingTrainingLuongHvd_problems.json")
TRAINING_DUPLICATES_FILE = os.path.join(DATA_DIR, "ProgrammingTrainingLuongHvd_duplicates.json")
TRAINING_TESTS_FILE = os.path.join(DATA_DIR, "ProgrammingTrainingLuongHvd_tests.json")
TRAINING_PROBLEM_PREFIX = "hustack-luonghvd-"
STATIC_DIR = os.path.join(BASE_DIR, "static")
DB_PATH = os.path.join(DATA_DIR, "ttud.db")
LECTURE_PDF_DIR = (
    os.environ.get("LECTURE_PDF_DIR")
    or (
        os.path.join(os.path.dirname(BASE_DIR), "pdf-shared")
        if os.path.isdir(os.path.join(os.path.dirname(BASE_DIR), "pdf-shared"))
        else ""
    )
)
COMPAT_INC_DIR = os.path.join(BASE_DIR, "compat")

if os.name == "nt":
    try:
        import ctypes
        # SEM_FAILCRITICALERRORS | SEM_NOGPFAULTERRORBOX: prevent Windows Error Reporting from hanging crashed C++ child processes
        ctypes.windll.kernel32.SetErrorMode(0x0001 | 0x0002)
    except Exception:
        pass

MINGW_BIN = r"C:\msys64\ucrt64\bin"


def find_gxx():
    env_cxx = os.environ.get("GXX_PATH") or os.environ.get("CXX")
    if env_cxx:
        return shutil.which(env_cxx) or env_cxx

    if os.name == "nt":
        for win_gxx in (
            shutil.which("g++"),
            r"C:\msys64\ucrt64\bin\g++.exe",
            r"C:\msys64\mingw64\bin\g++.exe",
            r"C:\MinGW\bin\g++.exe",
            r"C:\TDM-GCC-64\bin\g++.exe",
            r"C:\Program Files (x86)\Dev-Cpp\MinGW64\bin\g++.exe",
        ):
            if win_gxx and os.path.isfile(win_gxx):
                return win_gxx
        return "g++"

    if sys.platform == "darwin":
        # Prefer GNU g++ from Homebrew (has native <bits/stdc++.h>) before Apple Clang
        search_dirs = ["/opt/homebrew/bin", "/usr/local/bin"]
        path_dirs = os.environ.get("PATH", "").split(os.pathsep)
        all_dirs = search_dirs + [d for d in path_dirs if d and d not in search_dirs]
        for ver in ("15", "14", "13", "12", "11"):
            for d in all_dirs:
                cand = os.path.join(d, f"g++-{ver}")
                if os.path.isfile(cand) and os.access(cand, os.X_OK):
                    return cand
        for d in all_dirs:
            cand = os.path.join(d, "g++")
            if os.path.isfile(cand) and os.access(cand, os.X_OK):
                return cand
        return shutil.which("g++") or shutil.which("clang++") or "g++"

    return shutil.which("g++") or shutil.which("clang++") or "g++"


GXX_PATH = find_gxx()


def now_iso():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_judge_env():
    env = os.environ.copy()
    extra_bins = []
    gxx_dir = os.path.dirname(GXX_PATH) if GXX_PATH else ""
    if gxx_dir and os.path.isdir(gxx_dir):
        extra_bins.append(gxx_dir)
    if os.path.isdir(MINGW_BIN) and MINGW_BIN not in extra_bins:
        extra_bins.append(MINGW_BIN)
    if extra_bins:
        env["PATH"] = os.pathsep.join(extra_bins) + os.pathsep + env.get("PATH", "")
    return env


DEBUG_MANAGER = debugger.DebugManager(GXX_PATH, COMPAT_INC_DIR, get_judge_env)


def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = get_db()
    cur = conn.cursor()
    cur.execute("PRAGMA journal_mode=WAL;")
    cur.execute("""
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            problem_id TEXT NOT NULL,
            code TEXT NOT NULL,
            verdict TEXT NOT NULL,
            passed INTEGER NOT NULL,
            total INTEGER NOT NULL,
            max_time_ms INTEGER NOT NULL,
            compile_error TEXT DEFAULT '',
            details_json TEXT DEFAULT '[]',
            created_at TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS problem_status (
            problem_id TEXT PRIMARY KEY,
            solved INTEGER DEFAULT 0,
            attempts INTEGER DEFAULT 0,
            best_time_ms INTEGER,
            last_verdict TEXT DEFAULT '',
            last_submitted_at TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            problem_id TEXT PRIMARY KEY,
            content TEXT NOT NULL DEFAULT '',
            updated_at TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS drafts (
            problem_id TEXT PRIMARY KEY,
            code TEXT NOT NULL DEFAULT '',
            updated_at TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS roadmap_checked (
            day INTEGER PRIMARY KEY,
            checked INTEGER DEFAULT 0,
            updated_at TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS exam_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exam_id TEXT NOT NULL,
            title TEXT NOT NULL,
            track TEXT NOT NULL,
            total_score REAL NOT NULL,
            duration_used_sec INTEGER NOT NULL,
            problems_json TEXT NOT NULL,
            feedback TEXT DEFAULT '',
            created_at TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS mistakes (
            problem_id TEXT PRIMARY KEY,
            last_verdict TEXT NOT NULL DEFAULT '',
            tag TEXT NOT NULL DEFAULT '',
            note TEXT NOT NULL DEFAULT '',
            fail_count INTEGER NOT NULL DEFAULT 1,
            resolved INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL
        )
    """)
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS judge_jobs (
            id INTEGER PRIMARY KEY, pid TEXT NOT NULL, session TEXT NOT NULL,
            submitted REAL NOT NULL, release_at REAL NOT NULL, code TEXT NOT NULL,
            result TEXT, submission_id INTEGER, error TEXT, acknowledged INTEGER DEFAULT 0
        );
        CREATE INDEX IF NOT EXISTS unread_jobs ON judge_jobs(id) WHERE acknowledged=0;
        CREATE UNIQUE INDEX IF NOT EXISTS pending_problem ON judge_jobs(pid)
            WHERE submission_id IS NULL AND error IS NULL;
    """)
    conn.execute("UPDATE judge_jobs SET error=?, code='' WHERE result IS NULL AND error IS NULL AND submission_id IS NULL",
                 ("Máy chấm đã khởi động lại. Hãy nộp lại bài.",))
    conn.commit()
    conn.close()
    publish_ready()


def safe_pid(pid):
    if not isinstance(pid, str) or not re.fullmatch(r"[a-zA-Z0-9_-]+", pid):
        return None
    pdir = os.path.join(PROBLEMS_DIR, pid)
    if not os.path.isdir(pdir):
        return None
    return pdir


CONTEST_EXAMPLE = re.compile(r"^[ \t]*(?:examples?|exmple|ví dụ)[ \t]*:?[ \t]*$", re.I | re.M)
CONTEST_SAMPLE = re.compile(
    r"\s*(?:input|dữ liệu)[ \t]*:?[ \t]*\n(.*?)"
    r"^[ \t]*(?:output|ouput|kết quả)[ \t]*:?[ \t]*\n(.*?)"
    r"(?=^[ \t]*(?:(?:input|dữ liệu)[ \t]*:?|[-=]{5,})[ \t]*$"
    r"|^[ \t]*(?:explanation|explain|giải thích)\b|\Z)",
    re.I | re.M | re.S,
)


def contest_samples(statement):
    samples = []
    # Some example sections contain several Input/Output pairs without repeated headings.
    for section in CONTEST_EXAMPLE.split(statement)[1:]:
        start = 0
        while True:
            match = CONTEST_SAMPLE.match(section, start)
            if not match:
                break
            sample_input, sample_output = (value.strip("\n") for value in match.groups())
            sample = {"input": sample_input, "output": sample_output}
            if sample_input.strip() and sample_output.strip() and sample not in samples:
                samples.append(sample)
            start = match.end()
    return samples


@lru_cache(maxsize=1)
def load_contest_aliases():
    with open(TRAINING_DUPLICATES_FILE, encoding="utf-8") as f:
        return {TRAINING_PROBLEM_PREFIX + pid.lower(): target for pid, target in json.load(f).items()}


@lru_cache(maxsize=1)
def load_contest_test_packs():
    with open(TRAINING_TESTS_FILE, encoding="utf-8") as f:
        return {
            source_id: {
                "checker": pack["checker"],
                "cases": {f"{i:02d}": pair for i, pair in enumerate(pack["cases"], 1)},
            }
            for source_id, pack in json.load(f).items()
        }


TRAINING_TOPICS = {
    "graph-traversal": ("phienbanphattrienphanmem-luonghvd", "onhiemnguonnuoc-luonghvd",
                        "trungtamdieuphoi-luonghvd", "MAZE"),
    "graph-advanced": ("PRAP", "COUNT_SPANNING_TREE", "TSP_DYN_SEC"),
    "branch-bound": ("BCA", "BCA_LARGE", "TAXI", "MIN_MAX_VRP_V2024", "TSP_TIME_WINDOWS",
                     "PROJECT_SCHED_ASSIGN", "STAFF_ROUTE_MANTENANCE_LARGE", "CVRP_NOT_EMPTY_ROUTE",
                     "TIMETABLE_ASSIGN_SLOT_ROOM_2_CLASS"),
    "backtrack-gen": ("QUEEN_LARGE", "puzzle_8number_2", "COUNT_INTEGER_LINEAR_EQUATION",
                      "DIGITS_ICT_K62", "GEN_C_K_N", "GEN_K_NUM_NON_DESC_SUM_EQ_N"),
    "dp-1d": ("MAX_SBUSEQ",),
    "dp-knapsack": ("REPRESENTATION_N_SUM",),
    "geometry": ("MIN_BOUNDING_RECT", "GEOMETRY_CHECK_CONVEX_HULL", "GEOMETRY_COMPUTE_CONVEX_HULL"),
    "math": ("SIMPLEX_TABULAR", "MULTIPLICATION_BIG_NUM"),
    "stl-basic": ("NEXT_DATE_TIME", "TELCO_BASIC_QUERY", "TOP_SIGNAL", "CODE_GEN_STD_DBMS",
                  "CHECK_TSP_PRECEDENCE", "KEY_GEN_DB"),
}

TRAINING_HINTS = {
    "GEN_C_K_N": ["Cần k số tăng dần. Mỗi tiền tố chỉ nối thêm số lớn hơn phần tử cuối.",
                  "Ở vị trí i từ 1, thử từ last+1 đến n−k+i. Đủ k số thì in rồi quay lui.",
                  "Với k=n chỉ có một dòng. Đọc k trước n và duyệt ứng viên tăng dần."],
    "BCA": ["Tạo danh sách giáo viên cho từng môn và ma trận xung đột.",
            "Gán môn ít lựa chọn trước. Thử giáo viên hợp lệ, tăng tải, đệ quy rồi hoàn tác.",
            "Nếu tải mới đạt best thì nhánh này không cải thiện. In −1 khi hết nhánh mà chưa có nghiệm."],
    "TAXI": ["Sức chứa một người nên sau khi đón i phải đi thẳng đến i+n.",
             "Duyệt thứ tự đón. DP theo tập khách đã trả và khách cuối cùng, cộng chi phí đến điểm đón và trả kế tiếp.",
             "Tính cạnh từ kho tới khách đầu và từ lần trả cuối về kho. Thử n=1."],
    "MAX_SBUSEQ": ["Đoạn cần tìm phải liên tiếp và có ít nhất một phần tử.",
                   "Gọi end là tổng tốt nhất kết thúc ở vị trí hiện tại. Chọn bắt đầu mới hoặc nối vào đoạn trước.",
                   "Khởi tạo end và best bằng phần tử đầu, thử dãy toàn âm. Chỉ cần một lần duyệt."],
    "MAZE": ["Mỗi bước có cùng chi phí. BFS từ ô xuất phát cho khoảng cách ngắn nhất.",
             "Đưa các ô trống kề chưa thăm vào hàng đợi. Khi tới biên, cộng một bước ra ngoài.",
             "Ô xuất phát ở biên cho đáp án 1. Hết hàng đợi vẫn chưa tới biên thì in −1."],
    "trungtamdieuphoi-luonghvd": ["Tính tổng khoảng cách từ gốc 0 và kích thước từng cây con.",
                                "Đổi gốc từ u sang con v làm size[v] đỉnh gần hơn một bước, các đỉnh còn lại xa hơn một bước.",
                                "ans[v] = ans[u] + n − 2 × size[v]. Dùng long long và tránh đệ quy sâu trên cây dây."],
}


@lru_cache(maxsize=1)
def load_contest_problems():
    with open(TRAINING_CONTEST_FILE, encoding="utf-8-sig") as f:
        contest = json.load(f)
    problems = {}
    topics = {pid: topic for topic, ids in TRAINING_TOPICS.items() for pid in ids}
    aliases = load_contest_aliases()
    packs = load_contest_test_packs()
    levels = {"Easy": "Dễ", "Medium": "Trung bình", "Hard": "Khó"}
    for entry in contest["problems"]:
        source_id = entry["problemId"]
        pid = TRAINING_PROBLEM_PREFIX + source_id.lower()
        if pid in aliases:
            continue
        pack = packs.get(source_id)
        test_count = len(pack["cases"]) if pack else 0
        problems[pid] = {
            "id": pid,
            "title": entry["name"],
            "track": "practice",
            "topic": topics.get(source_id, "stl-basic"),
            "hints": TRAINING_HINTS.get(source_id, []),
            "has_guide": source_id in TRAINING_HINTS,
            "difficulty": levels.get(entry["level"], entry["level"]),
            "exam_tags": [],
            "time_limit_ms": 2000,
            "test_count": test_count,
            "judge_available": test_count > 0,
            "has_checker": bool(pack and pack["checker"] != "tokens"),
            "source": {
                "contest_id": contest["contestId"],
                "problem_id": source_id,
                "code": entry["code"],
                "url": entry["url"],
            },
            "statement": entry["statementText"],
            "samples": contest_samples(entry["statementText"]),
        }
    return problems


def get_contest_problem(pid):
    if isinstance(pid, str) and pid.startswith(TRAINING_PROBLEM_PREFIX):
        return load_contest_problems().get(pid)
    return None


def problem_exists(pid):
    return bool(safe_pid(pid) or get_contest_problem(pid))


def practice_metadata(meta):
    # Keep original IDs and source files so existing progress and drafts still resolve.
    if meta.get("track") == "midterm":
        meta["track"] = "foundation"
    meta.pop("allow_midterm", None)
    meta.pop("midterm_slot", None)
    meta["exam_tags"] = [re.sub(r"(?i)^(?:GK|Giữa k[ỳì])\b", "Đề", tag)
                         for tag in meta.get("exam_tags", [])]
    return meta

@lru_cache(maxsize=1)
def cached_summaries():
    items = []
    if not os.path.isdir(PROBLEMS_DIR):
        return items
    for pid in sorted(os.listdir(PROBLEMS_DIR)):
        meta_path = os.path.join(PROBLEMS_DIR, pid, "meta.json")
        if os.path.isfile(meta_path):
            with open(meta_path, "r", encoding="utf-8") as f:
                m = practice_metadata(json.load(f))
            pattern = ""
            guide_path = os.path.join(PROBLEMS_DIR, pid, "guide.json")
            if os.path.isfile(guide_path):
                try:
                    with open(guide_path, "r", encoding="utf-8") as gf:
                        pattern = json.load(gf).get("pattern", "")
                except Exception:
                    pass
            has_gen = os.path.isfile(os.path.join(PROBLEMS_DIR, pid, "gen.py"))
            items.append({
                "id": m["id"],
                "title": m["title"],
                "track": m["track"],
                "topic": m["topic"],
                "pattern": pattern,
                "has_gen": has_gen,
                "has_guide": os.path.isfile(guide_path),
                "difficulty": m["difficulty"],
                "elo": m.get("elo", 1200),
                "exam_tags": m.get("exam_tags", []),
                "time_limit_ms": m.get("time_limit_ms", 1000),
                "has_official_tests": m.get("has_official_tests", False),
                "has_checker": m.get("has_checker", False),
                "test_count": m.get("test_count", 0),
                "theory_chapter": m.get("theory_chapter", "chap1"),
                "subtags": m.get("subtags", []),
            })
    return items


def load_all_problem_summaries():
    return [dict(item) for item in cached_summaries()]


def load_problem_bank_summaries():
    local = load_all_problem_summaries()
    return local + [
        {key: value for key, value in meta.items() if key not in ("statement", "samples", "hints")}
        for meta in load_contest_problems().values()
    ]


def normalize_output(s):
    lines = [line.rstrip() for line in s.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def preview_text(s, limit=600):
    s = s.replace("\r\n", "\n")
    if len(s) <= limit:
        return s
    return s[:limit] + f"\n... (cắt bớt, tổng {len(s)} ký tự)"


def compile_cpp(code, tmpdir, name="main"):
    src_path = os.path.join(tmpdir, f"{name}.cpp")
    exe_name = f"{name}.exe" if os.name == "nt" else name
    exe_path = os.path.join(tmpdir, exe_name)
    with open(src_path, "w", encoding="utf-8") as f:
        f.write(code)
    cmd = [GXX_PATH, "-O2", "-std=c++17", "-Wall"]
    if os.name == "nt":
        cmd.append("-Wl,--stack,268435456")
    if os.path.isdir(COMPAT_INC_DIR):
        cmd.extend(["-idirafter", COMPAT_INC_DIR])
    cmd.extend([src_path, "-o", exe_path])
    try:
        comp = subprocess.run(
            cmd,
            env=get_judge_env(),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=25,
        )
    except FileNotFoundError:
        return None, f"Không tìm thấy trình biên dịch C++ ({GXX_PATH}). Hãy cài g++ hoặc Xcode Command Line Tools."
    except subprocess.TimeoutExpired:
        return None, "Biên dịch quá thời gian (25s)."
    if comp.returncode != 0:
        return None, comp.stderr or comp.stdout or "Lỗi biên dịch không xác định"
    return exe_path, ""


def compute_stats(problems, status_map):
    total = solved = 0
    foundation_total = foundation_solved = final_total = final_solved = 0
    by_topic = {}
    for p in problems:
        if not p.get("judge_available", True):
            continue
        total += 1
        st = status_map.get(p["id"], {})
        is_ac = bool(st.get("solved", 0))
        if is_ac:
            solved += 1
        if p["track"] == "foundation":
            foundation_total += 1
            if is_ac:
                foundation_solved += 1
        elif p["track"] == "final":
            final_total += 1
            if is_ac:
                final_solved += 1
        t = p["topic"]
        if not t:
            continue
        if t not in by_topic:
            by_topic[t] = {"total": 0, "solved": 0}
        by_topic[t]["total"] += 1
        if is_ac:
            by_topic[t]["solved"] += 1
    return {
        "total": total,
        "solved": solved,
        "foundation_total": foundation_total,
        "foundation_solved": foundation_solved,
        "final_total": final_total,
        "final_solved": final_solved,
        "by_topic": by_topic,
    }


def judge_run_sample(pid, code, custom_input):
    pdir = safe_pid(pid)
    if pdir:
        with open(os.path.join(pdir, "meta.json"), "r", encoding="utf-8") as f:
            meta = json.load(f)
    else:
        meta = get_contest_problem(pid)
    if not meta:
        return {"error": "Không tìm thấy bài tập"}, 404
    tl_sec = max(0.5, meta.get("time_limit_ms", 1000) / 1000.0)

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        exe_path, err = compile_cpp(code, tmpdir)
        if not exe_path:
            return {"verdict": "CE", "compile_error": err, "output": "", "time_ms": 0}, 200
        t0 = time.perf_counter()
        try:
            res = subprocess.run(
                [exe_path],
                input=custom_input,
                env=get_judge_env(),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=tl_sec,
            )
            dt_ms = int((time.perf_counter() - t0) * 1000)
            if res.returncode != 0:
                return {
                    "verdict": "RE",
                    "output": preview_text(res.stdout, 4000),
                    "stderr": preview_text(res.stderr or f"Exit code {res.returncode}", 1500),
                    "time_ms": dt_ms,
                }, 200
            return {
                "verdict": "OK",
                "output": preview_text(res.stdout, 8000),
                "stderr": preview_text(res.stderr, 1000),
                "time_ms": dt_ms,
            }, 200
        except subprocess.TimeoutExpired:
            dt_ms = int((time.perf_counter() - t0) * 1000)
            return {
                "verdict": "TLE",
                "output": "",
                "stderr": f"Vượt quá giới hạn thời gian ({meta.get('time_limit_ms', 1000)} ms)",
                "time_ms": dt_ms,
            }, 200


def evaluate_submission(pid, code):
    pdir = safe_pid(pid)
    if pdir:
        with open(os.path.join(pdir, "meta.json"), "r", encoding="utf-8") as f:
            meta = json.load(f)
        tests_dir = os.path.join(pdir, "tests")
        test_names = [os.path.splitext(os.path.basename(path))[0] for path in sorted(glob.glob(os.path.join(tests_dir, "*.in")))]
        checker_path = os.path.join(pdir, "checker.py")
        has_checker = os.path.isfile(checker_path)
        contest_pack = None
    else:
        meta = get_contest_problem(pid)
        if not meta:
            return {"error": "Không tìm thấy bài tập"}, 404
        contest_pack = load_contest_test_packs().get(meta["source"]["problem_id"])
        test_names = list(contest_pack["cases"]) if contest_pack else []
        has_checker = False
    total = len(test_names)
    if not total:
        return {"error": "Bài này chưa có bộ test chấm cục bộ."}, 400
    tl_ms = meta.get("time_limit_ms", 1000)
    tl_sec = max(0.5, tl_ms / 1000.0)

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        exe_path, cerr = compile_cpp(code, tmpdir)
        if not exe_path:
            verdict = "CE"
            passed = 0
            max_time = 0
            details = []
        else:
            details = []
            passed = 0
            max_time = 0
            overall = "AC"
            tle_count = 0
            env = get_judge_env()

            for tname in test_names:
                if tle_count >= 2:
                    details.append({
                        "test": tname,
                        "verdict": "SKIP",
                        "time_ms": 0,
                        "note": "Bỏ qua vì đã TLE quá 2 test trước đó",
                    })
                    continue

                if contest_pack:
                    inp_data, exp_data = contest_pack["cases"][tname]
                else:
                    inf = os.path.join(tests_dir, tname + ".in")
                    outf = os.path.join(tests_dir, tname + ".out")
                    with open(inf, "r", encoding="utf-8", errors="replace") as fi:
                        inp_data = fi.read()
                    exp_data = ""
                    if os.path.isfile(outf):
                        with open(outf, "r", encoding="utf-8", errors="replace") as fo:
                            exp_data = fo.read()

                t0 = time.perf_counter()
                try:
                    res = subprocess.run(
                        [exe_path],
                        input=inp_data,
                        env=env,
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        timeout=tl_sec,
                    )
                    dt_ms = int((time.perf_counter() - t0) * 1000)
                    max_time = max(max_time, dt_ms)
                    if res.returncode != 0:
                        if overall == "AC":
                            overall = "RE"
                        details.append({
                            "test": tname,
                            "verdict": "RE",
                            "time_ms": dt_ms,
                            "input_preview": preview_text(inp_data, 500),
                            "expected_preview": preview_text(exp_data, 500),
                            "actual_preview": preview_text(res.stderr or f"Runtime Error (Exit code {res.returncode})", 500),
                        })
                        continue

                    if has_checker:
                        act_path = os.path.join(tmpdir, f"act_{tname}.out")
                        with open(act_path, "w", encoding="utf-8") as fa:
                            fa.write(res.stdout)
                        chk = subprocess.run(
                            [sys.executable, checker_path, inf, outf, act_path],
                            capture_output=True,
                            text=True,
                            encoding="utf-8",
                            errors="replace",
                            timeout=10,
                        )
                        if chk.returncode == 0:
                            passed += 1
                            details.append({"test": tname, "verdict": "AC", "time_ms": dt_ms})
                        else:
                            if overall == "AC":
                                overall = "WA"
                            details.append({
                                "test": tname,
                                "verdict": "WA",
                                "time_ms": dt_ms,
                                "input_preview": preview_text(inp_data, 500),
                                "expected_preview": preview_text(exp_data, 500),
                                "actual_preview": preview_text(res.stdout, 500),
                                "checker_msg": (chk.stdout or chk.stderr or "").strip(),
                            })
                    else:
                        if contest_pack:
                            matched = luonghvd_checkers.matches(
                                contest_pack["checker"], inp_data, exp_data, res.stdout, meta["statement"]
                            )
                        else:
                            matched = normalize_output(res.stdout) == normalize_output(exp_data)
                        if matched:
                            passed += 1
                            details.append({"test": tname, "verdict": "AC", "time_ms": dt_ms})
                        else:
                            if overall == "AC":
                                overall = "WA"
                            details.append({
                                "test": tname,
                                "verdict": "WA",
                                "time_ms": dt_ms,
                                "input_preview": preview_text(inp_data, 500),
                                "expected_preview": preview_text(exp_data, 500),
                                "actual_preview": preview_text(res.stdout, 500),
                            })
                except subprocess.TimeoutExpired:
                    dt_ms = int((time.perf_counter() - t0) * 1000)
                    max_time = max(max_time, dt_ms)
                    tle_count += 1
                    if overall == "AC":
                        overall = "TLE"
                    details.append({
                        "test": tname,
                        "verdict": "TLE",
                        "time_ms": dt_ms,
                        "input_preview": preview_text(inp_data, 500),
                        "expected_preview": preview_text(exp_data, 500),
                        "actual_preview": f"Quá thời gian cho phép ({tl_ms} ms)",
                    })
            verdict = overall

    return {"problem_id": pid, "verdict": verdict, "passed": passed, "total": total,
            "max_time_ms": max_time, "compile_error": cerr, "details": details}, 200


def record_submission(conn, code, result, ts):
    pid = result["problem_id"]
    verdict, passed, total = result["verdict"], result["passed"], result["total"]
    max_time, cerr, details = result["max_time_ms"], result["compile_error"], result["details"]
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO submissions (problem_id, code, verdict, passed, total, max_time_ms, compile_error, details_json, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (pid, code, verdict, passed, total, max_time, cerr, json.dumps(details, ensure_ascii=False), ts),
    )
    sub_id = cur.lastrowid

    cur.execute("SELECT solved, attempts, best_time_ms FROM problem_status WHERE problem_id = ?", (pid,))
    row = cur.fetchone()
    prev_solved = row["solved"] if row else 0
    prev_attempts = row["attempts"] if row else 0
    prev_best = row["best_time_ms"] if row else None
    new_solved = 1 if (prev_solved or verdict == "AC") else 0
    new_best = prev_best
    if verdict == "AC":
        new_best = max_time if prev_best is None else min(prev_best, max_time)

    cur.execute(
        """
        INSERT INTO problem_status (problem_id, solved, attempts, best_time_ms, last_verdict, last_submitted_at)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(problem_id) DO UPDATE SET
            solved = excluded.solved,
            attempts = excluded.attempts,
            best_time_ms = excluded.best_time_ms,
            last_verdict = excluded.last_verdict,
            last_submitted_at = excluded.last_submitted_at
        """,
        (pid, new_solved, prev_attempts + 1, new_best, verdict, ts),
    )
    if verdict != "AC":
        cur.execute(
            """
            INSERT INTO mistakes (problem_id, last_verdict, tag, note, fail_count, resolved, updated_at)
            VALUES (?, ?, '', '', 1, 0, ?)
            ON CONFLICT(problem_id) DO UPDATE SET
                last_verdict = excluded.last_verdict,
                fail_count = mistakes.fail_count + 1,
                resolved = 0,
                updated_at = excluded.updated_at
            """,
            (pid, verdict, ts),
        )
    else:
        cur.execute(
            "UPDATE mistakes SET resolved = 1, updated_at = ? WHERE problem_id = ?",
            (ts, pid),
        )
    return sub_id


def result_with_status(conn, result):
    pid = result["problem_id"]
    statuses = {row["problem_id"]: dict(row) for row in conn.execute("SELECT * FROM problem_status")}
    mistake = conn.execute("SELECT * FROM mistakes WHERE problem_id=?", (pid,)).fetchone()
    return dict(result, problem_status=statuses.get(pid), mistake=dict(mistake) if mistake else None,
                stats=compute_stats(load_problem_bank_summaries(), statuses))


def judge_submit(pid, code):
    result, status = evaluate_submission(pid, code)
    if status != 200:
        return result, status
    with closing(get_db()) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        result["created_at"] = now_iso()
        result["submission_id"] = record_submission(conn, code, result, result["created_at"])
        return result_with_status(conn, result), 200


judge_workers = ThreadPoolExecutor(max_workers=2)


def publish_ready():
    with closing(get_db()) as conn, conn:
        due = conn.execute("""SELECT 1 FROM judge_jobs WHERE submission_id IS NULL
            AND result IS NOT NULL AND release_at<=? AND error IS NULL LIMIT 1""", (time.time(),)).fetchone()
        if not due:
            return
        conn.execute("BEGIN IMMEDIATE")
        jobs = conn.execute("""SELECT * FROM judge_jobs WHERE submission_id IS NULL
            AND result IS NOT NULL AND release_at<=? AND error IS NULL""", (time.time(),)).fetchall()
        for job in jobs:
            result = json.loads(job["result"])
            ts = datetime.fromtimestamp(job["submitted"]).isoformat(timespec="seconds")
            sub_id = record_submission(conn, job["code"], result, ts)
            conn.execute("UPDATE judge_jobs SET submission_id=?, code='', result=NULL WHERE id=?", (sub_id, job["id"]))


def run_job(job_id, pid, code):
    try:
        result, status = evaluate_submission(pid, code)
        if status != 200:
            raise ValueError(result["error"])
        with closing(get_db()) as conn, conn:
            conn.execute("UPDATE judge_jobs SET result=? WHERE id=?", (json.dumps(result), job_id))
        publish_ready()
    except Exception as exc:
        with closing(get_db()) as conn, conn:
            conn.execute("UPDATE judge_jobs SET error=?, code='' WHERE id=? AND submission_id IS NULL",
                         (str(exc) or "Lỗi máy chấm", job_id))


def enqueue_submission(body):
    now = time.time()
    pid, code = body.get("problem_id"), body.get("code")
    session = body.get("session", "")
    if not problem_exists(pid) or not isinstance(code, str) or not isinstance(session, str):
        return {"error": "Dữ liệu bài nộp không hợp lệ"}, 400
    deadline = body.get("deadline")
    if session and (not isinstance(deadline, (int, float)) or now * 1000 >= deadline):
        return {"error": "Đã hết thời gian thi"}, 400
    key = "exam_delay_sec" if session else "practice_delay_sec"
    with closing(get_db()) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        setting = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        delay = int(setting[0]) if setting else 0
        try:
            job_id = conn.execute("""INSERT INTO judge_jobs(pid, session, submitted, release_at, code)
                VALUES(?,?,?,?,?)""", (pid, session, now, now + delay, code)).lastrowid
        except sqlite3.IntegrityError:
            return {"error": "Bài này đang chấm"}, 409
    judge_workers.submit(run_job, job_id, pid, code)
    return {"id": job_id}, 202


def job_updates():
    publish_ready()
    with closing(get_db()) as conn:
        jobs = []
        for row in conn.execute("""SELECT id,pid,session,submission_id,error FROM judge_jobs
                WHERE acknowledged=0 ORDER BY id"""):
            job = dict(row)
            if row["submission_id"]:
                result = dict(conn.execute("""SELECT id AS submission_id,problem_id,verdict,passed,total,
                    max_time_ms,compile_error,details_json,created_at FROM submissions WHERE id=?""",
                    (row["submission_id"],)).fetchone())
                result["details"] = json.loads(result.pop("details_json"))
                job["result"] = result_with_status(conn, result)
            jobs.append(job)
        return jobs


def judge_stress_test(pid, code, max_iters=60):
    pdir = safe_pid(pid)
    if not pdir:
        if get_contest_problem(pid):
            return {"error": "Bài HUSTack này chưa hỗ trợ Stress test."}, 400
        return {"error": "Không tìm thấy bài tập"}, 404
    gen_path = os.path.join(pdir, "gen.py")
    ref_path = os.path.join(pdir, "ref.cpp")
    if not os.path.isfile(gen_path) or not os.path.isfile(ref_path):
        return {"error": "Bài này chưa có bộ sinh test ngẫu nhiên (gen.py) hoặc ref.cpp."}, 400
    checker_path = os.path.join(pdir, "checker.py")
    has_checker = os.path.isfile(checker_path)
    with open(os.path.join(pdir, "meta.json"), "r", encoding="utf-8") as f:
        meta = json.load(f)
    tl_sec = max(0.5, meta.get("time_limit_ms", 1000) / 1000.0)
    with open(ref_path, "r", encoding="utf-8", errors="replace") as rf:
        ref_code = rf.read()

    max_iters = max(1, min(int(max_iters or 60), 150))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        user_exe, cerr = compile_cpp(code, tmpdir, "user")
        if not user_exe:
            return {"status": "CE", "compile_error": cerr}, 200
        ref_exe, rerr = compile_cpp(ref_code, tmpdir, "ref")
        if not ref_exe:
            return {"error": f"Lỗi biên dịch ref.cpp: {rerr}"}, 500

        env = get_judge_env()
        gen_dir = os.path.join(tmpdir, "gen_tests")
        os.makedirs(gen_dir, exist_ok=True)
        try:
            g_res = subprocess.run(
                [sys.executable, gen_path, gen_dir],
                capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15,
            )
        except Exception as e:
            return {"error": f"Lỗi chạy gen.py: {e}"}, 500
        if g_res.returncode != 0:
            return {"error": f"gen.py lỗi: {g_res.stderr or g_res.stdout}"}, 500

        in_files = sorted(glob.glob(os.path.join(gen_dir, "*.in")))
        if not in_files:
            return {"error": "gen.py không sinh ra file .in nào."}, 500

        t_start = time.perf_counter()
        tested = 0
        for it, inf in enumerate(in_files[:max_iters], 1):
            if time.perf_counter() - t_start > 15.0:
                return {"status": "PASSED", "iters": tested, "note": "Dừng do đạt ngưỡng thời gian 15s."}, 200
            inp_data = open(inf, "r", encoding="utf-8", errors="replace").read()

            try:
                r_res = subprocess.run(
                    [ref_exe], input=inp_data, env=env,
                    capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=max(2.0, tl_sec),
                )
            except Exception as e:
                return {"error": f"ref.cpp lỗi ở test #{it}: {e}"}, 500
            exp_data = r_res.stdout

            try:
                u_res = subprocess.run(
                    [user_exe], input=inp_data, env=env,
                    capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=tl_sec,
                )
            except subprocess.TimeoutExpired:
                return {
                    "status": "FOUND", "iter": it, "seed": os.path.basename(inf), "verdict": "TLE",
                    "input_preview": preview_text(inp_data, 800),
                    "expected_preview": preview_text(exp_data, 800),
                    "actual_preview": f"Quá thời gian ({int(tl_sec * 1000)} ms)",
                }, 200

            if u_res.returncode != 0:
                return {
                    "status": "FOUND", "iter": it, "seed": os.path.basename(inf), "verdict": "RE",
                    "input_preview": preview_text(inp_data, 800),
                    "expected_preview": preview_text(exp_data, 800),
                    "actual_preview": preview_text(u_res.stderr or f"Exit code {u_res.returncode}", 800),
                }, 200

            ok = False
            checker_msg = ""
            if has_checker:
                exp_p = os.path.join(tmpdir, "st.exp")
                act_p = os.path.join(tmpdir, "st.act")
                open(exp_p, "w", encoding="utf-8").write(exp_data)
                open(act_p, "w", encoding="utf-8").write(u_res.stdout)
                chk = subprocess.run(
                    [sys.executable, checker_path, inf, exp_p, act_p],
                    capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=10,
                )
                ok = (chk.returncode == 0)
                checker_msg = (chk.stdout or chk.stderr or "").strip()
            else:
                ok = (normalize_output(u_res.stdout) == normalize_output(exp_data))

            if not ok:
                return {
                    "status": "FOUND", "iter": it, "seed": os.path.basename(inf), "verdict": "WA",
                    "checker_msg": checker_msg,
                    "input_preview": preview_text(inp_data, 800),
                    "expected_preview": preview_text(exp_data, 800),
                    "actual_preview": preview_text(u_res.stdout, 800),
                }, 200
            tested = it

    return {"status": "PASSED", "iters": tested}, 200


FINAL_SLOT_TOPICS = {
    1: {"stl-basic", "prefix-sum", "two-pointers", "greedy", "graph-traversal"},
    2: {"stl-basic", "prefix-sum", "two-pointers", "greedy", "graph-traversal", "graph-shortest-mst"},
    3: {"backtrack-gen", "dp-1d", "dp-subseq", "dp-knapsack", "graph-traversal", "graph-shortest-mst", "divide-conquer"},
    4: {"dp-1d", "dp-subseq", "dp-knapsack", "dp-grid", "graph-shortest-mst", "graph-advanced", "branch-bound"},
    5: {"graph-advanced", "graph-shortest-mst", "dp-grid", "dp-knapsack", "branch-bound"},
}

FINAL_SLOT_BANDS = {
    "easy": {
        1: (800, 1100),
        2: (1000, 1250),
        3: (1150, 1350),
        4: (1250, 1550),
        5: (1550, 1750),
    },
    "standard": {
        1: (850, 1200),
        2: (1100, 1350),
        3: (1200, 1450),
        4: (1350, 1700),
        5: (1650, 1950),
    },
    "hard": {
        1: (1050, 1250),
        2: (1200, 1400),
        3: (1300, 1550),
        4: (1500, 1800),
        5: (1750, 2100),
    },
}

FINAL_AVG_TARGETS = {
    "easy": (1150, 1350),
    "standard": (1300, 1500),
    "hard": (1450, 1700),
}


def _query_avoid_sets(db_path, avoid_solved=True, avoid_recent=True):
    solved_ids = set()
    recent_ids = set()
    if not db_path or not os.path.isfile(db_path):
        return solved_ids, recent_ids
    conn = None
    try:
        conn = sqlite3.connect(db_path, timeout=5)
        cur = conn.cursor()
        if avoid_solved:
            try:
                cur.execute("SELECT DISTINCT problem_id FROM submissions WHERE verdict = 'AC'")
                solved_ids.update(r[0] for r in cur.fetchall() if r[0])
            except sqlite3.Error:
                pass
            try:
                cur.execute("SELECT problem_id FROM problem_status WHERE solved = 1")
                solved_ids.update(r[0] for r in cur.fetchall() if r[0])
            except sqlite3.Error:
                pass
        if avoid_recent:
            try:
                cur.execute("SELECT problems_json FROM exam_history WHERE track IN ('final', 'final-drill') ORDER BY id DESC LIMIT 5")
                for (pj,) in cur.fetchall():
                    try:
                        items = json.loads(pj or "[]")
                        if isinstance(items, list):
                            for item in items:
                                if isinstance(item, str):
                                    recent_ids.add(item)
                                elif isinstance(item, dict):
                                    pid = item.get("problem_id") or item.get("id")
                                    if pid:
                                        recent_ids.add(pid)
                    except Exception:
                        pass
            except sqlite3.Error:
                pass
    except sqlite3.Error:
        pass
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
    return solved_ids, recent_ids


def _filter_band_with_widening(pool, band):
    if not pool or band is None:
        return list(pool)
    lo, hi = band
    filtered = [p for p in pool if lo <= p.get("elo", 1200) <= hi]
    step = 100
    while not filtered and step <= 1000:
        filtered = [p for p in pool if (lo - step) <= p.get("elo", 1200) <= (hi + step)]
        step += 100
    return filtered if filtered else list(pool)


def _is_valid_elo_progression(chosen):
    elos = [p.get("elo", 1200) for p in chosen]
    if len(elos) != 5:
        return False
    return elos[0] <= elos[1] <= elos[2] <= elos[3] < elos[4]


def _pick_from_slot(tiered_pool, avoid_ids):
    fresh = [p for p in tiered_pool if p["id"] not in avoid_ids]
    if fresh and random.random() < 0.85:
        return random.choice(fresh)
    return random.choice(tiered_pool)


def _fallback_monotonic_tuple(slot_pools, avoid_ids, require_final_curriculum=False):
    # Deterministic fallback for 5-problem final exam
    s1 = sorted(slot_pools[1], key=lambda p: (p["id"] in avoid_ids, p.get("elo", 1200)))
    s2 = sorted(slot_pools[2], key=lambda p: (p["id"] in avoid_ids, p.get("elo", 1200)))
    s3 = sorted(slot_pools[3], key=lambda p: (p["id"] in avoid_ids, p.get("elo", 1200)))
    s4 = sorted(slot_pools[4], key=lambda p: (p["id"] in avoid_ids, p.get("elo", 1200)))
    s5 = sorted(slot_pools[5], key=lambda p: (p["id"] in avoid_ids, -p.get("elo", 1200)))
    for p1 in s1:
        for p2 in s2:
            if p2["id"] == p1["id"] or p2["elo"] < p1["elo"]:
                continue
            for p3 in s3:
                if p3["id"] in (p1["id"], p2["id"]) or p3["elo"] < p2["elo"]:
                    continue
                for p4 in s4:
                    if p4["id"] in (p1["id"], p2["id"], p3["id"]) or p4["elo"] < p3["elo"]:
                        continue
                    for p5 in s5:
                        if p5["id"] in (p1["id"], p2["id"], p3["id"], p4["id"]) or p5["elo"] <= p4["elo"]:
                            continue
                        cand = [p1, p2, p3, p4, p5]
                        if require_final_curriculum:
                            final_cnt = sum(
                                1 for p in cand
                                if p.get("track") == "final" or p.get("topic", "").startswith("graph")
                            )
                            if final_cnt < 2:
                                continue
                        return cand
    return None


def generate_exam(params=None, db_path=DB_PATH):
    params = params or {}
    track = str(params.get("track") or "final").strip().lower()
    if track != "final":
        raise ValueError(f"Invalid track: {track}")
    preset_level = str(params.get("preset_level") or "standard").strip().lower()
    if preset_level not in ("easy", "standard", "hard", "custom"):
        raise ValueError(f"Invalid preset_level: {preset_level}")
    drill_slot = params.get("drill_slot")
    if drill_slot is not None:
        drill_slot = int(drill_slot)
        if drill_slot not in FINAL_SLOT_TOPICS:
            raise ValueError(f"Invalid drill_slot: {drill_slot}")

    avoid_solved = bool(params.get("avoid_solved", True))
    avoid_recent = bool(params.get("avoid_recent", True))

    target_min = params.get("target_elo_min")
    target_max = params.get("target_elo_max")
    if target_min is not None:
        target_min = int(target_min)
    if target_max is not None:
        target_max = int(target_max)

    all_problems = load_all_problem_summaries()
    solved_ids, recent_ids = _query_avoid_sets(db_path, avoid_solved=avoid_solved, avoid_recent=avoid_recent)
    avoid_ids = solved_ids | recent_ids

    level_labels = {
        "easy": "Khởi động / Dễ",
        "standard": "Chuẩn",
        "hard": "Nâng cao / Khó",
        "custom": "Tùy chỉnh",
    }

    slots = tuple(FINAL_SLOT_TOPICS)
    slot_full = {s: [p for p in all_problems if p["topic"] in FINAL_SLOT_TOPICS[s]]
                 for s in slots}
    slot_full[5] = [p for p in slot_full[5] if p.get("elo", 1200) >= 1500] or slot_full[5]
    bands = FINAL_SLOT_BANDS.get(preset_level)
    if drill_slot is not None:
        base_pool = slot_full[drill_slot]
        band = bands[drill_slot] if bands else (
            (target_min if target_min is not None else 800, target_max if target_max is not None else 1950)
        )
        tiered = _filter_band_with_widening(base_pool, band)
        if not tiered:
            raise RuntimeError(f"Empty drill pool for slot={drill_slot}")
        chosen = _pick_from_slot(tiered, avoid_ids)
        mins = int(params.get("duration_minutes") or (12, 20, 25, 30, 33)[drill_slot - 1])
        return {
            "exam_id": f"drill-s{drill_slot}-{preset_level}-{int(time.time())}-{random.randint(100, 999)}",
            "title": f"Luyện tốc độ Câu {drill_slot} cuối kỳ ({mins} phút · {level_labels[preset_level]})",
            "track": "final",
            "mode": "drill",
            "drill_slot": drill_slot,
            "preset_level": preset_level,
            "archetype": "final_5",
            "duration_seconds": mins * 60,
            "weights": [2.0],
            "max_score": 2.0,
            "avg_elo": int(chosen.get("elo", 1200)),
            "problems": [chosen["id"]],
            "problem_details": [chosen],
            "teacher_intro": (
                f"Chế độ Luyện tập trung Câu {drill_slot} cuối kỳ: hoàn thành trọn vẹn 1 bài chuẩn vị trí Câu {drill_slot} "
                f"trong {mins} phút (thang 2 điểm, khóa gợi ý như thi thật)."
            ),
        }

    slot_tiered = {
        s: _filter_band_with_widening(slot_full[s], bands[s] if bands else None)
        for s in slots
    }
    avg_lo, avg_hi = FINAL_AVG_TARGETS.get(
        preset_level,
        (
            target_min if target_min is not None else 1250,
            target_max if target_max is not None else 1550,
        ),
    )

    if avg_lo > avg_hi:
        avg_lo, avg_hi = avg_hi, avg_lo

    for s in slots:
        if not slot_tiered[s]:
            raise RuntimeError(f"Empty problem pool for track={track}, slot={s}")

    prob_count = len(slots)
    best_cand = None
    best_cost = None

    for _ in range(80):
        cand = [_pick_from_slot(slot_tiered[s], avoid_ids) for s in slots]
        if len({p["id"] for p in cand}) != prob_count:
            continue
        if not _is_valid_elo_progression(cand):
            continue
        final_cnt = sum(
            1 for p in cand
            if p.get("track") == "final" or p.get("topic", "").startswith("graph")
        )
        if final_cnt < 2:
            continue

        avg_elo = sum(p.get("elo", 1200) for p in cand) / float(prob_count)
        if avg_elo < avg_lo:
            elo_dist = avg_lo - avg_elo
        elif avg_elo > avg_hi:
            elo_dist = avg_elo - avg_hi
        else:
            elo_dist = 0.0

        avoid_penalty = sum(
            (10000 if p["id"] in solved_ids else 0) + (5000 if p["id"] in recent_ids else 0)
            for p in cand
        )
        cost = avoid_penalty + elo_dist + random.uniform(0.0, 5.0)
        if best_cost is None or cost < best_cost:
            best_cost = cost
            best_cand = cand

    if best_cand is None:
        best_cand = (
            _fallback_monotonic_tuple(slot_tiered, avoid_ids, require_final_curriculum=True)
            or _fallback_monotonic_tuple(slot_full, avoid_ids, require_final_curriculum=True)
        )
    if best_cand is None:
        raise RuntimeError(f"Unable to generate valid {prob_count}-problem exam for track={track}, level={preset_level}")

    avg_elo = int(round(sum(p.get("elo", 1200) for p in best_cand) / float(prob_count)))
    if preset_level == "custom":
        level_labels["custom"] = f"Tùy chỉnh ({avg_lo}–{avg_hi})"
    track_label = "Cuối kỳ (5 bài)"
    exam_id = f"gen-{track}-{preset_level}-{int(time.time())}-{random.randint(100, 999)}"
    title = f"Đề {track_label} Tự sinh · {level_labels[preset_level]}"
    weights = [2.0] * 5
    teacher_intro = f"Đề cuối kỳ mức {level_labels[preset_level]} · Elo TB {avg_elo} · 5 bài × 2 điểm · 120 phút."
    return {
        "exam_id": exam_id,
        "title": title,
        "track": track,
        "mode": "exam",
        "preset_level": preset_level,
        "archetype": "final_5",
        "duration_seconds": 7200,
        "weights": weights,
        "max_score": 10.0,
        "avg_elo": avg_elo,
        "problems": [p["id"] for p in best_cand],
        "problem_details": best_cand,
        "teacher_intro": teacher_intro,
    }


class TTUDHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # Keep console clean

    def send_json(self, obj, status=200):
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        if len(raw) >= 4096 and "gzip" in self.headers.get("Accept-Encoding", ""):
            raw = gzip.compress(raw, compresslevel=1)
            self.send_header("Content-Encoding", "gzip")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def read_json_body(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > 2_000_000:
            return None
        raw = self.rfile.read(length).decode("utf-8", errors="replace")
        return json.loads(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/jobs":
            return self.send_json(job_updates())

        if path == "/api/bootstrap":
            with open(os.path.join(DATA_DIR, "roadmap.json"), "r", encoding="utf-8") as f:
                roadmap = json.load(f)
            with open(os.path.join(DATA_DIR, "theory.json"), "r", encoding="utf-8") as f:
                theory = json.load(f)
            # Merge bai giang chi tiet (data/lessons/<chapId>.json) vao tung chuong
            lessons_dir = os.path.join(DATA_DIR, "lessons")
            for chap in theory.get("chapters", []):
                lp = os.path.join(lessons_dir, chap.get("id", "") + ".json")
                if os.path.isfile(lp):
                    try:
                        with open(lp, "r", encoding="utf-8") as f:
                            chap["lesson"] = json.load(f)
                    except Exception as e:
                        print(f"[WARN] Loi doc {lp}: {e}")
            rec_path = os.path.join(DATA_DIR, "recognition.json")
            if os.path.isfile(rec_path):
                with open(rec_path, "r", encoding="utf-8") as f:
                    theory["recognition"] = json.load(f)
            vt_path = os.path.join(DATA_DIR, "cheatsheet_vt.json")
            if os.path.isfile(vt_path):
                with open(vt_path, "r", encoding="utf-8") as f:
                    theory["cheatsheet_vt"] = json.load(f)
            mock_exams_path = os.path.join(DATA_DIR, "mock_exams.json")
            mock_exams = {}
            if os.path.isfile(mock_exams_path):
                with open(mock_exams_path, "r", encoding="utf-8") as f:
                    mock_exams = json.load(f)
            problems = load_problem_bank_summaries()

            conn = get_db()
            cur = conn.cursor()
            cur.execute("SELECT * FROM problem_status")
            status_map = {r["problem_id"]: dict(r) for r in cur.fetchall()}
            cur.execute("SELECT day, checked FROM roadmap_checked")
            roadmap_checked = {str(r["day"]): r["checked"] for r in cur.fetchall()}
            cur.execute("SELECT * FROM mistakes")
            mistakes_map = {r["problem_id"]: dict(r) for r in cur.fetchall()}
            cur.execute("SELECT key, value FROM settings")
            settings = {r["key"]: r["value"] for r in cur.fetchall()}
            cur.execute("SELECT * FROM exam_history WHERE track IN ('final', 'final-drill') ORDER BY id DESC LIMIT 30")
            exam_history = []
            for r in cur.fetchall():
                d = dict(r)
                try:
                    d["problems"] = json.loads(d.pop("problems_json") or "[]")
                except Exception:
                    d["problems"] = []
                exam_history.append(d)
            conn.close()

            for p in problems:
                p["status"] = status_map.get(p["id"], {
                    "solved": 0, "attempts": 0, "best_time_ms": None, "last_verdict": "", "last_submitted_at": None
                })
            return self.send_json({
                "roadmap": roadmap,
                "theory": theory,
                "mock_exams": mock_exams,
                "exam_history": exam_history,
                "problems": problems,
                "roadmap_checked": roadmap_checked,
                "mistakes": mistakes_map,
                "settings": settings,
                "stats": compute_stats(problems, status_map),
                "gxx_path": GXX_PATH,
                "gdb_path": debugger.GDB_PATH or "",
                "debugger_backend": debugger.ACTIVE_BACKEND or "",
                "debugger_path": debugger.ACTIVE_DEBUGGER_PATH or "",
            })

        if path.startswith("/api/problem/"):
            parts = path[len("/api/problem/"):].split("/")
            pid = parts[0]
            if pid.startswith(TRAINING_PROBLEM_PREFIX):
                pid = load_contest_aliases().get(pid, pid)
            pdir = safe_pid(pid)
            contest_meta = get_contest_problem(pid) if not pdir else None
            if not pdir and not contest_meta:
                return self.send_json({"error": "Not found"}, 404)
            contest_pack = load_contest_test_packs().get(contest_meta["source"]["problem_id"]) if contest_meta else None

            if len(parts) == 2 and parts[1] == "test-preview":
                qs = parse_qs(parsed.query)
                tname = qs.get("name", [""])[0]
                if not re.match(r"^[a-zA-Z0-9._-]+$", tname):
                    return self.send_json({"error": "Invalid test name"}, 400)
                if not pdir:
                    pair = contest_pack["cases"].get(tname) if contest_pack else None
                    if pair is None:
                        return self.send_json({"error": "Test not found"}, 404)
                    inp, out = pair
                    return self.send_json({
                        "name": tname,
                        "input": inp[:4096],
                        "output": out[:4096],
                        "input_size": len(inp.encode("utf-8")),
                        "output_size": len(out.encode("utf-8")),
                    })
                tdir = os.path.join(pdir, "tests")
                inp_p = os.path.join(tdir, tname + ".in")
                out_p = os.path.join(tdir, tname + ".out")
                if not os.path.isfile(inp_p):
                    return self.send_json({"error": "Test not found"}, 404)
                inp = open(inp_p, "r", encoding="utf-8", errors="replace").read(4096)
                out = open(out_p, "r", encoding="utf-8", errors="replace").read(4096) if os.path.isfile(out_p) else ""
                return self.send_json({
                    "name": tname,
                    "input": inp,
                    "output": out,
                    "input_size": os.path.getsize(inp_p),
                    "output_size": os.path.getsize(out_p) if os.path.isfile(out_p) else 0,
                })

            if pdir:
                with open(os.path.join(pdir, "meta.json"), "r", encoding="utf-8") as f:
                    meta = practice_metadata(json.load(f))
                ref_path = os.path.join(pdir, "ref.cpp")
                ref_cpp = open(ref_path, "r", encoding="utf-8").read() if os.path.isfile(ref_path) else ""
                guide_path = os.path.join(pdir, "guide.json")
                if os.path.isfile(guide_path):
                    try:
                        with open(guide_path, "r", encoding="utf-8") as f:
                            meta["guide"] = json.load(f)
                    except Exception as e:
                        print(f"[WARN] Loi doc {guide_path}: {e}")
                tests_dir = os.path.join(pdir, "tests")
                test_names = sorted([os.path.splitext(f)[0] for f in os.listdir(tests_dir) if f.endswith(".in")]) if os.path.isdir(tests_dir) else []
            else:
                meta = dict(contest_meta)
                ref_cpp = ""
                tests_dir = os.path.relpath(TRAINING_TESTS_FILE, BASE_DIR) if contest_pack else ""
                test_names = list(contest_pack["cases"]) if contest_pack else []

            conn = get_db()
            cur = conn.cursor()
            cur.execute("SELECT content FROM notes WHERE problem_id = ?", (pid,))
            nrow = cur.fetchone()
            cur.execute("SELECT code FROM drafts WHERE problem_id = ?", (pid,))
            drow = cur.fetchone()
            cur.execute("""
                SELECT id, verdict, passed, total, max_time_ms, compile_error, details_json, code, created_at
                FROM submissions WHERE problem_id = ? ORDER BY id DESC LIMIT 20
            """, (pid,))
            subs = []
            for r in cur.fetchall():
                d = dict(r)
                try:
                    d["details"] = json.loads(d.pop("details_json") or "[]")
                except Exception:
                    d["details"] = []
                subs.append(d)
            cur.execute("SELECT * FROM problem_status WHERE problem_id = ?", (pid,))
            st = cur.fetchone()
            conn.close()

            meta["ref_cpp"] = ref_cpp
            meta["tests_dir"] = tests_dir
            meta["test_names"] = test_names
            meta["note"] = nrow["content"] if nrow else ""
            meta["draft"] = drow["code"] if drow else ""
            meta["submissions"] = subs
            meta["status"] = dict(st) if st else {"solved": 0, "attempts": 0, "best_time_ms": None, "last_verdict": ""}
            return self.send_json(meta)

        if path.startswith("/api/lecture/"):
            fname = os.path.basename(path[len("/api/lecture/"):])
            if not re.match(r"^lec\d+\.pdf$", fname):
                return self.send_json({"error": "Invalid filename"}, 400)
            if not LECTURE_PDF_DIR or not os.path.isdir(LECTURE_PDF_DIR):
                return self.send_json({"error": "Lecture PDF not found"}, 404)
            fpath = os.path.join(LECTURE_PDF_DIR, fname)
            if not os.path.isfile(fpath):
                return self.send_json({"error": "Lecture PDF not found"}, 404)
            with open(fpath, "rb") as f:
                data = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        # Serve static files
        rel = path.lstrip("/")
        if rel == "":
            rel = "index.html"
        fpath = os.path.normpath(os.path.join(STATIC_DIR, rel))
        if not fpath.startswith(os.path.normpath(STATIC_DIR)) or not os.path.isfile(fpath):
            self.send_error(404, "File not found")
            return
        ctype, _ = mimetypes.guess_type(fpath)
        if not ctype:
            ctype = "application/octet-stream"
        if ctype.startswith("text/") or ctype == "application/javascript":
            ctype += "; charset=utf-8"
        with open(fpath, "rb") as f:
            data = f.read()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            body = self.read_json_body()
        except Exception as e:
            return self.send_json({"error": f"Bad JSON: {e}"}, 400)
        if body is None:
            return self.send_json({"error": "Empty or oversized body"}, 400)

        if path == "/api/run-sample":
            res, code = judge_run_sample(
                body.get("problem_id", ""),
                body.get("code", ""),
                body.get("custom_input", ""),
            )
            return self.send_json(res, code)

        if path == "/api/jobs/ack":
            with closing(get_db()) as conn, conn:
                conn.execute("""UPDATE judge_jobs SET acknowledged=1 WHERE id=?
                    AND (submission_id IS NOT NULL OR error IS NOT NULL)""", (body.get("id"),))
            return self.send_json({"ok": True})

        if path == "/api/submit":
            if body.get("async"):
                return self.send_json(*enqueue_submission(body))
            res, code = judge_submit(
                body.get("problem_id", ""),
                body.get("code", ""),
            )
            return self.send_json(res, code)

        if path == "/api/stress-test":
            res, code = judge_stress_test(
                body.get("problem_id", ""),
                body.get("code", ""),
                body.get("max_iters", 60),
            )
            return self.send_json(res, code)

        if path == "/api/mistake":
            pid = body.get("problem_id", "")
            if not problem_exists(pid):
                return self.send_json({"error": "Invalid problem"}, 400)
            tag = str(body.get("tag", ""))[:80]
            note = str(body.get("note", ""))[:1000]
            resolved = 1 if body.get("resolved") else 0
            ts = now_iso()
            conn = get_db()
            conn.execute(
                """
                INSERT INTO mistakes (problem_id, last_verdict, tag, note, fail_count, resolved, updated_at)
                VALUES (?, '', ?, ?, 1, ?, ?)
                ON CONFLICT(problem_id) DO UPDATE SET
                    tag = excluded.tag,
                    note = excluded.note,
                    resolved = excluded.resolved,
                    updated_at = excluded.updated_at
                """,
                (pid, tag, note, resolved, ts),
            )
            conn.commit()
            cur = conn.cursor()
            cur.execute("SELECT * FROM mistakes WHERE problem_id = ?", (pid,))
            rec = dict(cur.fetchone())
            conn.close()
            return self.send_json({"ok": True, "mistake": rec})

        if path == "/api/notes":
            pid = body.get("problem_id", "")
            if not problem_exists(pid):
                return self.send_json({"error": "Invalid problem"}, 400)
            conn = get_db()
            conn.execute(
                """
                INSERT INTO notes (problem_id, content, updated_at) VALUES (?, ?, ?)
                ON CONFLICT(problem_id) DO UPDATE SET content = excluded.content, updated_at = excluded.updated_at
                """,
                (pid, body.get("content", ""), now_iso()),
            )
            conn.commit()
            conn.close()
            return self.send_json({"ok": True})

        if path == "/api/draft":
            pid = body.get("problem_id", "")
            if not problem_exists(pid):
                return self.send_json({"error": "Invalid problem"}, 400)
            conn = get_db()
            conn.execute(
                """
                INSERT INTO drafts (problem_id, code, updated_at) VALUES (?, ?, ?)
                ON CONFLICT(problem_id) DO UPDATE SET code = excluded.code, updated_at = excluded.updated_at
                """,
                (pid, body.get("code", ""), now_iso()),
            )
            conn.commit()
            conn.close()
            return self.send_json({"ok": True})

        if path == "/api/roadmap/toggle":
            try:
                day = int(body.get("day", 0))
            except (ValueError, TypeError):
                return self.send_json({"error": "Invalid day"}, 400)
            checked = 1 if body.get("checked") else 0
            conn = get_db()
            conn.execute(
                """
                INSERT INTO roadmap_checked (day, checked, updated_at) VALUES (?, ?, ?)
                ON CONFLICT(day) DO UPDATE SET checked = excluded.checked, updated_at = excluded.updated_at
                """,
                (day, checked, now_iso()),
            )
            conn.commit()
            conn.close()
            return self.send_json({"ok": True, "day": day, "checked": checked})

        if path == "/api/judge-settings":
            keys = ("practice_delay_sec", "exam_delay_sec")
            values = [(k, str(body.get(k, ""))) for k in keys]
            if any(not re.fullmatch(r"[0-9]{1,3}", v) or int(v) > 300 for _, v in values):
                return self.send_json({"error": "Chọn từ 0 đến 300 giây"}, 400)
            with closing(get_db()) as conn, conn:
                conn.executemany("INSERT OR REPLACE INTO settings(key,value) VALUES(?,?)", values)
            return self.send_json({"ok": True})

        if path == "/api/settings":
            key = str(body.get("key", ""))
            value = str(body.get("value", ""))
            if key in ("practice_delay_sec", "exam_delay_sec") and (
                    not re.fullmatch(r"[0-9]{1,3}", value) or int(value) > 300):
                return self.send_json({"error": "Chọn từ 0 đến 300 giây"}, 400)
            if not re.match(r"^[a-zA-Z0-9_-]{1,40}$", key):
                return self.send_json({"error": "Invalid key"}, 400)
            conn = get_db()
            conn.execute(
                """
                INSERT INTO settings (key, value) VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                (key, value),
            )
            conn.commit()
            conn.close()
            return self.send_json({"ok": True})

        if path == "/api/exam/generate":
            try:
                res = generate_exam(body or {}, db_path=DB_PATH)
                return self.send_json(res)
            except ValueError as e:
                return self.send_json({"error": str(e)}, 400)
            except Exception as e:
                return self.send_json({"error": str(e)}, 500)

        if path == "/api/exam/finish":
            exam_id = str(body.get("exam_id", "custom"))
            title = str(body.get("title", "Đề thi thử"))
            track = str(body.get("track", "final"))
            if track not in ("final", "final-drill"):
                return self.send_json({"error": "Chỉ hỗ trợ thi cuối kỳ"}, 400)
            try:
                total_score = float(body.get("total_score", 0.0))
                duration_used_sec = int(body.get("duration_used_sec", 0))
            except (ValueError, TypeError):
                return self.send_json({"error": "Invalid numeric score or duration"}, 400)
            problems = body.get("problems", [])
            feedback = str(body.get("feedback", ""))
            ts = now_iso()
            conn = get_db()
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO exam_history (exam_id, title, track, total_score, duration_used_sec, problems_json, feedback, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (exam_id, title, track, total_score, duration_used_sec, json.dumps(problems, ensure_ascii=False), feedback, ts),
            )
            new_id = cur.lastrowid
            conn.commit()
            conn.close()
            return self.send_json({
                "ok": True,
                "record": {
                    "id": new_id,
                    "exam_id": exam_id,
                    "title": title,
                    "track": track,
                    "total_score": total_score,
                    "duration_used_sec": duration_used_sec,
                    "problems": problems,
                    "feedback": feedback,
                    "created_at": ts,
                }
            })

        if path == "/api/debug/start":
            res = DEBUG_MANAGER.start(
                body.get("code", ""),
                body.get("stdin", ""),
                body.get("breakpoints", []),
                body.get("watches", []),
                prev_session_id=body.get("session_id"),
            )
            return self.send_json(res)

        if path == "/api/debug/action":
            res = DEBUG_MANAGER.action(
                body.get("session_id", ""),
                body.get("action", ""),
                line=body.get("line"),
                level=body.get("level"),
            )
            return self.send_json(res)

        if path == "/api/debug/breakpoints":
            res = DEBUG_MANAGER.sync_breakpoints(
                body.get("session_id", ""),
                body.get("breakpoints", []),
            )
            return self.send_json(res)

        if path == "/api/debug/watches":
            res = DEBUG_MANAGER.set_watches(
                body.get("session_id", ""),
                body.get("watches", []),
            )
            return self.send_json(res)

        if path == "/api/debug/stop":
            res = DEBUG_MANAGER.stop(body.get("session_id", ""))
            return self.send_json(res)

        return self.send_json({"error": "Not found"}, 404)


def get_lan_ips():
    ips = []
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            if ip and not ip.startswith("127."):
                ips.append(ip)
    except OSError:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if ip and not ip.startswith("127.") and ip not in ips:
                ips.append(ip)
    except OSError:
        pass
    return ips


class JudgeServer(ThreadingHTTPServer):
    def service_actions(self):
        super().service_actions()
        # Publish due results even if the browser was closed during the delay.
        try:
            publish_ready()
        except sqlite3.OperationalError as exc:
            print(f"Chưa cập nhật được kết quả chấm: {exc}")


def main():
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", sys.argv[1] if len(sys.argv) > 1 else 8765))
    server = JudgeServer((host, port), TTUDHandler)
    init_db()
    print(f"TTUD Local Judge & Learning App running at http://127.0.0.1:{port}")
    if host == "0.0.0.0":
        for ip in get_lan_ips():
            print(f"LAN / Network access: http://{ip}:{port}")
    print(f"C++ Compiler: {GXX_PATH}")
    dbg_info = f"{debugger.ACTIVE_BACKEND} ({debugger.ACTIVE_DEBUGGER_PATH})" if debugger.ACTIVE_BACKEND else "Not found"
    print(f"C++ Debugger: {dbg_info}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
        server.server_close()


if __name__ == "__main__":
    main()
