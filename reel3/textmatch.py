"""Comparaison floue de mots arabes (squelette consonantique, substitutions phonétiquement proches moins coûteuses)."""
import re
CONF = [set("تدط"), set("كق"), set("سصثزذظض"), set("حهخع"), set("غخ"), set("بف"), set("جش"), set("ةه"), set("نم"), set("لر")]
def norm(w):
    w = re.sub(r"[ً-ْــ]", "", w); w = re.sub("[إأآٱ]", "ا", w); w = w.replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    return re.sub(r"[^ء-يA-Za-z0-9]", "", w)
def skel(w):
    w = norm(w)
    if re.match(r"[A-Za-z]", w): return w.lower()
    first, rest = w[:1], w[1:]
    rest = re.sub("[اويى]", "", rest)       # voyelles longues et semi-voyelles : peu fiables en transcription
    return (first if first not in "ال" else first) + rest
def sub_cost(a, b):
    if a == b: return 0.0
    for g in CONF:
        if a in g and b in g: return 0.45
    return 1.0
def wdist(a, b):
    n, m = len(a), len(b)
    if n == 0 or m == 0: return float(max(n, m))
    d = list(range(m + 1)); d = [float(x) for x in d]
    for i in range(1, n + 1):
        prev, d[0] = d[0], float(i)
        for j in range(1, m + 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + sub_cost(a[i - 1], b[j - 1])); prev, d[j] = d[j], cur
    return d[m]
def sim(w1, w2):
    a, b = skel(w1), skel(w2)
    if not a or not b: return 0.0
    if a.startswith("ال") and len(a) > 3: a = a[2:]
    if b.startswith("ال") and len(b) > 3: b = b[2:]
    return max(0.0, 1 - wdist(a, b) / max(len(a), len(b)))
