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
    for extra_json in ("mock_exams.json", "roadmap.json", "theory.json", "cheatsheet_vt.json"):
        jp = os.path.join(DATA_DIR, extra_json)
        if os.path.isfile(jp):
            try:
                with open(jp, "r", encoding="utf-8") as f:
                    json.load(f)
            except Exception as e:
                errors.append(f"{jp}: {e}")
        else:
            errors.append(f"Missing {jp}")
    print(f"[JSON Audit] meta.json={meta_count}, guide.json={guide_count}, errors={len(errors)}")
    if errors:
        for err in errors:
            print(f"  ERROR: {err}")
        sys.exit(1)


def print_midterm_pool_counts():
    problems = server.load_all_problem_summaries()
    midterm_pool = [p for p in problems if server.is_midterm_eligible(p)]
    print(f"\n[Midterm 4-Slot Pool Counts · Total eligible={len(midterm_pool)}]")
    for s in (1, 2, 3, 4):
        slot_items = [p for p in midterm_pool if p.get("midterm_slot") == s]
        std_items = [p for p in slot_items if p.get("topic") in server.MIDTERM_STD_TOPICS[s]]
        tier_counts = {}
        for lvl in ("easy", "standard", "hard"):
            lo, hi = server.MIDTERM_SLOT_BANDS[lvl][s]
            tier_counts[lvl] = sum(1 for p in slot_items if lo <= p.get("elo", 1200) <= hi)
        print(
            f"  Slot {s}: total={len(slot_items)} (std_2025={len(std_items)}) | "
            f"easy={tier_counts['easy']}, standard={tier_counts['standard']}, hard={tier_counts['hard']}"
        )


def test_generator():
    print("\n[Generator Stress Test: 100 runs x 3 levels x 2 archetypes (4-problem Midterm)]")
    for arch in ("standard_2025", "variant_mix"):
        for lvl in ("easy", "standard", "hard"):
            avg_elos = []
            for i in range(100):
                exam = server.generate_exam({"track": "midterm", "preset_level": lvl, "archetype": arch})
                pids = exam["problems"]
                details = exam["problem_details"]
                assert len(pids) == 4, f"{arch}/{lvl} run {i}: expected 4 problems, got {len(pids)}"
                assert len(set(pids)) == 4, f"{arch}/{lvl} run {i}: duplicate IDs in {pids}"
                assert exam["weights"] == [2.5, 2.5, 2.5, 2.5]
                for idx, p in enumerate(details, 1):
                    assert p.get("midterm_slot") == idx, (
                        f"{arch}/{lvl} run {i}: B{idx} ({p['id']}) has midterm_slot={p.get('midterm_slot')}"
                    )
                    assert server.is_midterm_eligible(p), f"{arch}/{lvl} run {i}: ineligible {p['id']}"
                    assert not p.get("topic", "").startswith("graph"), f"{arch}/{lvl} run {i}: graph {p['id']}"
                    assert p.get("theory_chapter") != "chap5", f"{arch}/{lvl} run {i}: chap5 {p['id']}"
                    assert p["id"] not in server.MIDTERM_FORBIDDEN_GRAPH_IDS, f"{arch}/{lvl} run {i}: forbidden {p['id']}"
                    t_low = p.get("title", "").lower()
                    assert not any(kw in t_low for kw in ("đồ thị", "cây khung", "spanning tree", "dijkstra", "kruskal", "bipartite", "tarjan")), f"Graph title leaked: {p['id']}"
                    if arch == "standard_2025":
                        assert p.get("topic") in server.MIDTERM_STD_TOPICS[idx], (
                            f"std_2025/{lvl} B{idx} ({p['id']}) unexpected topic {p.get('topic')}"
                        )
                elos = [p["elo"] for p in details]
                assert elos[0] <= elos[1] <= min(elos[2], elos[3]), (
                    f"{arch}/{lvl} run {i}: invalid Elo progression {elos} for {pids}"
                )
                avg_elos.append(exam["avg_elo"])
            print(
                f"  {arch:14s} | {lvl:8s}: 100/100 passed | avg_elo min={min(avg_elos)}, max={max(avg_elos)}, "
                f"mean={round(sum(avg_elos)/len(avg_elos), 1)}"
            )

    # Test single-slot drills
    for s in (1, 2, 3, 4):
        d = server.generate_exam({"track": "midterm", "drill_slot": s, "preset_level": "standard"})
        assert d["mode"] == "drill" and len(d["problems"]) == 1
        assert d["problem_details"][0]["midterm_slot"] == s
        assert d["weights"] == [2.5]
    print("  Slot Drill (Slots 1..4): all passed")

    # Sanity check custom midterm (4 probs) and final (5 probs)
    custom_exam = server.generate_exam({
        "track": "midterm", "preset_level": "custom", "target_elo_min": 1150, "target_elo_max": 1350
    })
    assert len(set(custom_exam["problems"])) == 4
    final_exam = server.generate_exam({"track": "final", "preset_level": "standard"})
    assert len(set(final_exam["problems"])) == 5
    f_elos = [p["elo"] for p in final_exam["problem_details"]]
    assert f_elos[0] <= f_elos[1] <= f_elos[2] <= f_elos[3] < f_elos[4]
    print(f"  Custom 4-prob midterm & 5-prob final sanity checks passed (final avg_elo={final_exam['avg_elo']})")


def audit_mock_exams():
    print("\n[Mock Exams Preset Audit]")
    with open(MOCK_EXAMS_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    by_id = {p["id"]: p for p in server.load_all_problem_summaries()}
    presets = data.get("presets", [])
    mismatches = []
    for preset in presets:
        pid_list = preset.get("problems", [])
        track = preset.get("track")
        preset_id = preset.get("id")
        weights = preset.get("weights", [])
        exp_len = 4 if track == "midterm" else 5
        if len(pid_list) != exp_len or len(set(pid_list)) != exp_len:
            mismatches.append(f"{preset_id}: expected {exp_len} unique problems, got {pid_list}")
            continue
        if len(weights) != exp_len or abs(sum(weights) - 10.0) > 1e-6:
            mismatches.append(f"{preset_id}: invalid weights {weights}")
        for idx, pid in enumerate(pid_list, 1):
            p = by_id.get(pid)
            if not p:
                mismatches.append(f"{preset_id} B{idx}: missing problem {pid}")
                continue
            if track == "midterm":
                if not server.is_midterm_eligible(p):
                    mismatches.append(f"{preset_id} B{idx} ({pid}): not midterm-eligible")
                if p.get("topic", "").startswith("graph") or p.get("theory_chapter") == "chap5":
                    mismatches.append(f"{preset_id} B{idx} ({pid}): forbidden graph/chap5 in midterm")
    print(f"  Checked {len(presets)} presets (12 midterm 4-prob + 6 final 5-prob), errors={len(mismatches)}")
    if mismatches:
        for m in mismatches:
            print(f"  ERROR: {m}")
        sys.exit(1)


if __name__ == "__main__":
    validate_problem_jsons()
    print_midterm_pool_counts()
    test_generator()
    audit_mock_exams()
