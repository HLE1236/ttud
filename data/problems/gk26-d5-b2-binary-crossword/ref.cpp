#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    vector<string> grid(n);
    for (int i = 0; i < n; ++i) cin >> grid[i];
    int m;
    cin >> m;
    vector<unsigned long long> dict;
    dict.reserve(m);
    for (int i = 0; i < m; ++i) {
        string s;
        cin >> s;
        if (s.size() > 50) continue;
        unsigned long long code = 1;
        for (char c : s) code = (code << 1) | (unsigned long long)(c - '0');
        dict.push_back(code);
    }
    sort(dict.begin(), dict.end());
    dict.erase(unique(dict.begin(), dict.end()), dict.end());

    long long ans = 0;
    for (int i = 0; i < n; ++i) {
        for (int l = 0; l < n; ++l) {
            unsigned long long code = 1;
            int lim = min(n, l + 50);
            for (int r = l; r < lim; ++r) {
                code = (code << 1) | (unsigned long long)(grid[i][r] - '0');
                if (binary_search(dict.begin(), dict.end(), code)) ++ans;
            }
        }
    }

    cout << ans << '\n';
    return 0;
}
