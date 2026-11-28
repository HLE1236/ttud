#include <bits/stdc++.h>
using namespace std;

int N, C, d[20], used_cap[20], best_ans, lb;

void Try(int idx, int days) {
    if (best_ans == lb || days >= best_ans) return;
    if (idx == N) {
        best_ans = min(best_ans, days);
        return;
    }
    unsigned int seen_mask = 0; // C <= 20 so used_cap[j] in 0..20 fits in bitmask!
    for (int j = 0; j < days; ++j) {
        int cur = used_cap[j];
        if (cur + d[idx] <= C && !(seen_mask & (1u << cur))) {
            seen_mask |= (1u << cur);
            used_cap[j] += d[idx];
            Try(idx + 1, days);
            used_cap[j] -= d[idx];
        }
    }
    if (days + 1 < best_ans) {
        used_cap[days] = d[idx];
        Try(idx + 1, days + 1);
        used_cap[days] = 0;
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    if (!(cin >> N >> C)) return 0;
    int sum = 0;
    for (int i = 0; i < N; ++i) {
        cin >> d[i];
        sum += d[i];
    }
    sort(d, d + N, greater<int>());
    best_ans = N;
    lb = (sum + C - 1) / C;
    Try(0, 0);
    cout << best_ans << '\n';
    return 0;
}
