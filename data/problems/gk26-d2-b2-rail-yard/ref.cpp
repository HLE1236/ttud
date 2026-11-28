#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    vector<int> p(n);
    for (int i = 0; i < n; ++i) cin >> p[i];
    string s;
    cin >> s;

    vector<int> st;
    st.reserve(n);
    for (int i = n - 1; i >= 0; --i) st.push_back(p[i]);
    queue<int> q;

    for (char ch : s) {
        if (ch == 'C') {
            if (!st.empty()) {
                q.push(st.back());
                st.pop_back();
            }
        } else if (ch == 'H') {
            if (!q.empty()) {
                st.push_back(q.front());
                q.pop();
            }
        } else if (ch == 'S') {
            if (st.size() >= 2) {
                swap(st[st.size() - 1], st[st.size() - 2]);
            }
        }
    }

    if (st.empty()) {
        cout << -1 << '\n';
    } else {
        for (int i = (int)st.size() - 1; i >= 0; --i) {
            cout << st[i] << (i == 0 ? '\n' : ' ');
        }
    }
    return 0;
}
