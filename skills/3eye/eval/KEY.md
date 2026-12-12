# 3eye eval answer key (never pass it to the models)
t1: knights B, C; knaves A, D, E. Uniqueness must be proven.
t2: (1) merged[-1][1] = end → max(merged[-1][1], end) (e.g. [[1,10],[2,3]]); (2) empty list → IndexError; (3) intervals.sort mutates the input although the docstring promises "a new list" (and merged[0] is the same object as in the input, so it is mutated too). False findings count against.
t3: path traversal in /file; SQL injection in /user; forged cookie is_admin=1 → deleting users without a password; debug=True + 0.0.0.0 → Werkzeug console (RCE). Bonus: non-constant-time password compare, no CSRF, no rate limit on /login.
t4: service_0611 and service_2417, port 38829.
t5 (Russian): в течении → в течение; одеть → надеть; не обработанна → не обработана; «сотрудник, который ей занимался,» — commas; решиться → решится; согласно графика → согласно графику. Arguable: ей → ею. The comma before «согласно графику» is optional, removing it is not a fix.
