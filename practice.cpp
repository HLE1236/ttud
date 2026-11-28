#include <bits/stdc++.h>
using namespace std;

const int maxN = 1e6 + 7;
int a[maxN], tree[maxN * 4];

void buildTree(int id, int l, int r)
{
    if (l == r)
    {
        tree[id] = a[l];
        return;
    }
    else
    {
        int mid = (l + r) / 2;
        buildTree(id, l, mid);
        buildTree(id, mid + 1, r);
        tree[id] = min(tree[id * 2], tree[id * 2 + 1]);
    }
}

int queryTree(int id, int l, int r, int u, int v)
{
    if (v < l || u > r)
    {
        return INT_MAX;
    }
    if (u <= l && r <= v)
    {
        return tree[id];
    }
    else
    {
        int mid = (l + r) / 2;
        return min(queryTree(id, l, mid, u, v), queryTree(id, mid + 1, r, u, v));
    }
}

int main()
{
    int n;
    int q = 0;
    cin >> n;
    for (int i = 0; i < n; i++)
    {
        cin >> a[i];
    }
    buildTree(0, 0, n - 1);
    int k;
    cin >> k;
    while (k--)
    {
        int i, j;
        cin >> i >> j;
        q += queryTree(a, 0, n - 1, i, j);
    }
    cout << q;
    return 0;
}