import sys
_, exp_path, act_path = sys.argv[1], sys.argv[2], sys.argv[3]
try:
    exp = float(open(exp_path, encoding="utf-8").read().strip().split()[0])
    act = float(open(act_path, encoding="utf-8").read().strip().split()[0])
except Exception as e:
    print(f"Không đọc được số thực: {e}")
    sys.exit(1)
if abs(act - exp) <= 1e-4:
    sys.exit(0)
print(f"Sai số vượt ngưỡng: expected={exp:.5f}, got={act:.5f}")
sys.exit(1)
