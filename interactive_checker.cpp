#include "validate.h" 
 
 
 #include <bits/stdc++.h> 
 using namespace std; 
 
 
 #define rep(i, a, b) for(int i = a; i < (b); ++i) 
 #define all(x) begin(x), end(x) 
 #define sz(x) (int)(x).size() 
 typedef long long ll; 
 typedef pair<int, int> pii; 
 typedef vector<int> vi; 
 typedef long double ld; 
 
 
 int main(int argc, char **argv) { 
   init_io(argc, argv); 
 
 
   ll N; 
   judge_in >> N; 
   cout << N << endl; 
 
 
   vector<vector<int>> A(N, vi(N)); 
   rep(i,0,N) rep(j,0,N) judge_in >> A[i][j]; 
 
 
   auto isMax = [&A](int v1, int v2) { 
     if (v1 && A[v1 - 1][v2] > A[v1][v2]) return false; 
     if (v2 && A[v1][v2 - 1] > A[v1][v2]) return false; 
 
 
     if (v1 + 1 != sz(A) && A[v1 + 1][v2] > A[v1][v2]) return false; 
     if (v2 + 1 != sz(A) && A[v1][v2 + 1] > A[v1][v2]) return false; 
     return true; 
   }; 
 
 
   ll queries = 0; 
   for (;;) { 
     char que; 
     cin >> que; 
     if (!cin) wrong_answer("eof1"); 
     if (que == '!') { 
       int x, y; 
       cin >> x >> y; 
       if (!cin) wrong_answer("eof2"); 
       if (x < 1 || x > N || y < 1 || y > N) wrong_answer("answer %d, %d is out of range [1, %d]", x, y, N); 
       --x; --y; 
       if (!isMax(x, y)) wrong_answer("wrong answer: %d,%d not local max", x, y); 
       break; 
     } else if (que == '?') { 
       if (queries == 3500) { 
         wrong_answer("too many queries"); 
       } 
       int x, y; 
       cin >> x >> y; 
       if (!cin) wrong_answer("eof3"); 
       if (x < 1 || x > N || y < 1 || y > N) { 
         wrong_answer("query %d, %d is out of range [1, %d]", x, y, N); 
       } 
       --x; --y; 
       cout << A[x][y] << endl; 
       queries++; 
     } else { 
       wrong_answer("bad query type %d", (int)que); 
     } 
   } 
 
 
   int garbage; 
   cin >> garbage; 
   if (cin) wrong_answer("expected eof"); 
 
 
   judge_message("%d queries", queries); 
   accept(); 
 } 
