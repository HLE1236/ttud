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


def audit_final_exams():
    bank = {p["id"]: p for p in server.load_problem_bank_summaries()}
    for folder in os.scandir(PROBLEMS_DIR):
        if folder.is_dir():
            assert folder.name in bank, f"Missing problem: {folder.name}"
    with open(MOCK_EXAMS_PATH, encoding="utf-8") as f:
        data = json.load(f)
    rules = data["exam_rules"]
    assert rules["problem_count"] == 5 and rules["duration_seconds"] == 7200
    assert [s["slot"] for s in rules["final_slots"]] == [1, 2, 3, 4, 5]
    assert sum(s["target_minutes"] for s in rules["final_slots"]) == 120

    def check_exam(exam):
        assert exam["track"] == "final"
        assert len(exam["problems"]) == len(set(exam["problems"])) == 5
        assert all(pid in bank for pid in exam["problems"])
        assert len(exam["weights"]) == 5 and sum(exam["weights"]) == 10

    for preset in data["presets"]:
        check_exam(preset)
    print(f"Bank: {len(bank)} problems, {len(data['presets'])} final presets")
    for level in ("easy", "standard", "hard", "custom"):
        options = dict(preset_level=level, avoid_solved=False, avoid_recent=False)
        if level == "custom":
            options.update(target_elo_min=1250, target_elo_max=1450)
        for _ in range(100):
            exam = server.generate_exam(options)
            check_exam(exam)
            assert exam["duration_seconds"] == 7200
            items = exam["problem_details"]
            assert server._is_valid_elo_progression(items)
            for slot, item in enumerate(items, 1):
                assert item["topic"] in server.FINAL_SLOT_TOPICS[slot]
        for s in rules["final_slots"]:
            slot = s["slot"]
            drill = server.generate_exam(dict(options, drill_slot=slot))
            assert drill["track"] == "final" and drill["weights"] == [2]
            assert drill["duration_seconds"] == s["target_minutes"] * 60
            assert drill["problem_details"][0]["topic"] in server.FINAL_SLOT_TOPICS[slot]
        print(f"{level}: 100 exams and 5 drills passed")


if __name__ == "__main__":
    validate_problem_jsons()
    audit_final_exams()
