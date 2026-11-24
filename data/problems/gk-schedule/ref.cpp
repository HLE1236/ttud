#include <bits/stdc++.h>
using namespace std;

int n;
int d[20];
int suf_sum[20];
int day_load[20];
int best_days;

void dfs(int idx, int num_days) {
    if (num_days >= best_days) return;
    if (idx == n) {
        best_days = num_days;
        return;
    }

    int rem_cap = 0;
    for (int j = 0; j < num_days; j++) {
        rem_cap += 6 - day_load[j];
    }
    int need = max(0, suf_sum[idx] - rem_cap);
    if (num_days + (need + 5) / 6 >= best_days) return;

    bool tried[7] = {false};
    for (int j = 0; j < num_days; j++) {
        if (day_load[j] + d[idx] <= 6 && !tried[day_load[j]]) {
            tried[day_load[j]] = true;
            day_load[j] += d[idx];
            dfs(idx + 1, num_days);
            day_load[j] -= d[idx];
        }
    }

    day_load[num_days] = d[idx];
    dfs(idx + 1, num_days + 1);
    day_load[num_days] = 0;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    if (!(cin >> n)) return 0;
    for (int i = 0; i < n; i++) cin >> d[i];

    sort(d, d + n, greater<int>());
    suf_sum[n] = 0;
    for (int i = n - 1; i >= 0; i--) {
        suf_sum[i] = suf_sum[i + 1] + d[i];
    }

    best_days = n;
    dfs(0, 0);
    cout << best_days << "\n";
    return 0;
}
