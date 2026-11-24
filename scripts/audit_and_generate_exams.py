import json
import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import server  # noqa: E402

DATA_DIR = os.path.join(ROOT_DIR, "data")
PROBLEMS_DIR = os.path.join(DATA_DIR, "problems")
MOCK_EXAMS_PATH = os.path.join(DATA_DIR, "mock_exams.json")


def validate_problem_jsons():
    meta_count = 0
    guide_count = 0
    errors = []
    for pid in sorted(os.listdir(PROBLEMS_DIR)):
        pdir = os.path.join(PROBLEMS_DIR, pid)
        if not os.path.isdir(pdir):
            continue
        meta_path = os.path.join(pdir, "meta.json")
        guide_path = os.path.join(pdir, "guide.json")
        if os.path.isfile(meta_path):
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    json.load(f)
                meta_count += 1
            except Exception as e:
                errors.append(f"{meta_path}: {e}")
        else:
            errors.append(f"Missing meta.json for {pid}")
        if os.path.isfile(guide_path):
            try:
                with open(guide_path, "r", encoding="utf-8") as f:
                    json.load(f)
                guide_count += 1
            except Exception as e:
                errors.append(f"{guide_path}: {e}")
    print(f"[JSON Audit] meta.json={meta_count}, guide.json={guide_count}, errors={len(errors)}")
    if errors:
        for err in errors:
            print(f"  ERROR: {err}")
        sys.exit(1)


def print_midterm_pool_counts():
    problems = server.load_all_problem_summaries()
    midterm_pool = [
        p for p in problems
        if p.get("track") == "midterm"
        and not p["id"].startswith("ck-")
        and p.get("theory_chapter") != "chap5"
        and not p.get("topic", "").startswith("graph")
        and p.get("midterm_slot") in (1, 2, 3, 4, 5)
    ]
    print("\n[Midterm Slot Pool Counts]")
    for s in (1, 2, 3, 4, 5):
        slot_items = [p for p in midterm_pool if p.get("midterm_slot") == s]
        tier_counts = {}
        for lvl in ("easy", "standard", "hard"):
            lo, hi = server.MIDTERM_SLOT_BANDS[lvl][s]
            tier_counts[lvl] = sum(1 for p in slot_items if lo <= p.get("elo", 1200) <= hi)
        print(
            f"  Slot {s}: total={len(slot_items)} | "
            f"easy={tier_counts['easy']}, standard={tier_counts['standard']}, hard={tier_counts['hard']}"
        )


def test_generator():
    print("\n[Generator Stress Test: 100 runs x 3 midterm levels]")
    for lvl in ("easy", "standard", "hard"):
        avg_elos = []
        for i in range(100):
            exam = server.generate_exam({"track": "midterm", "preset_level": lvl})
            pids = exam["problems"]
            details = exam["problem_details"]
            assert len(pids) == 5, f"{lvl} run {i}: expected 5 problems, got {len(pids)}"
            assert len(set(pids)) == 5, f"{lvl} run {i}: duplicate IDs in {pids}"
            for idx, p in enumerate(details, 1):
                assert p.get("midterm_slot") == idx, (
                    f"{lvl} run {i}: B{idx} ({p['id']}) has midterm_slot={p.get('midterm_slot')}"
                )
                assert not p["id"].startswith("ck-"), f"{lvl} run {i}: ck-* problem {p['id']}"
                assert not p.get("topic", "").startswith("graph"), f"{lvl} run {i}: graph problem {p['id']}"
                assert p.get("theory_chapter") != "chap5", f"{lvl} run {i}: chap5 problem {p['id']}"
            elos = [p["elo"] for p in details]
            assert elos[0] <= elos[1] <= elos[2] <= elos[3] < elos[4], (
                f"{lvl} run {i}: non-monotonic Elo {elos} for {pids}"
            )
            avg_elos.append(exam["avg_elo"])
        print(
            f"  {lvl}: 100/100 passed | avg_elo min={min(avg_elos)}, max={max(avg_elos)}, "
            f"mean={round(sum(avg_elos)/len(avg_elos), 1)}"
        )

    # Sanity check custom midterm and final
    custom_exam = server.generate_exam({
        "track": "midterm", "preset_level": "custom", "target_elo_min": 1200, "target_elo_max": 1350
    })
    assert len(set(custom_exam["problems"])) == 5
    final_exam = server.generate_exam({"track": "final", "preset_level": "standard"})
    assert len(set(final_exam["problems"])) == 5
    f_elos = [p["elo"] for p in final_exam["problem_details"]]
    assert f_elos[0] <= f_elos[1] <= f_elos[2] <= f_elos[3] < f_elos[4]
    print(f"  custom midterm & final sanity checks passed (final avg_elo={final_exam['avg_elo']})")


def audit_mock_exams():
    print("\n[Mock Exams Preset Audit]")
    if not os.path.isfile(MOCK_EXAMS_PATH):
        print("  mock_exams.json not found.")
        return
    with open(MOCK_EXAMS_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    by_id = {p["id"]: p for p in server.load_all_problem_summaries()}
    presets = data.get("presets", [])
    mismatches = []
    for preset in presets:
        pid_list = preset.get("problems", [])
        track = preset.get("track")
        preset_id = preset.get("id")
        if len(pid_list) != 5 or len(set(pid_list)) != 5:
            mismatches.append(f"{preset_id}: expected 5 unique problems, got {pid_list}")
            continue
        for idx, pid in enumerate(pid_list, 1):
            p = by_id.get(pid)
            if not p:
                mismatches.append(f"{preset_id} B{idx}: missing problem {pid}")
                continue
            if track == "midterm":
                if p.get("midterm_slot") != idx:
                    mismatches.append(
                        f"{preset_id} B{idx} ({pid}): midterm_slot={p.get('midterm_slot')} != {idx}"
                    )
                if pid.startswith("ck-") or p.get("topic", "").startswith("graph") or p.get("theory_chapter") == "chap5":
                    mismatches.append(f"{preset_id} B{idx} ({pid}): forbidden ck/graph/chap5 in midterm")
    print(f"  Checked {len(presets)} presets, mismatches={len(mismatches)}")
    for m in mismatches:
        print(f"  WARN: {m}")


if __name__ == "__main__":
    validate_problem_jsons()
    print_midterm_pool_counts()
    test_generator()
    audit_mock_exams()
