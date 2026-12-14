# Addendum D3 analysis (post hoc). Inputs: results*/, post3cpu/. Seed 2211, 4000 bootstrap resamples over items.
import json, re, numpy as np
from scipy.stats import chi2, binomtest
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import KFold
rng = np.random.default_rng(2211); B = 4000
MS = [("Qwen2.5-7B-Instruct","results"),("Phi-3.5-mini-instruct","results"),("Qwen2.5-14B-Instruct","results_ext"),("phi-4","results_ext"),("OLMo-2-1124-7B-Instruct","results_ext")]
DS = ["CyberMetric-2000-v1","secqa_v1_test","secqa_v2_test"]
ABS = re.compile(r"\b(always|never|all|none|only|must|any|every|entirely|completely|cannot)\b", re.I)
def holm(ps):
    o = np.argsort(ps); m = len(ps); adj = np.zeros(m); run = 0
    for r, i in enumerate(o):
        run = max(run, (m - r) * ps[i]); adj[i] = min(1, run)
    return adj
def cq(M):
    k = M.shape[1]; Cj = M.sum(0); Ri = M.sum(1); T = M.sum(); den = k * T - (Ri ** 2).sum()
    if den == 0: return 1.0
    return float(chi2.sf((k - 1) * (k * (Cj ** 2).sum() - T ** 2) / den, k - 1))
def ci(v):
    v = np.asarray(v, float); n = len(v)
    b = [v[rng.integers(0, n, n)].mean() for _ in range(B)]
    lo, hi = np.percentile(b, [2.5, 97.5]); return round(float(v.mean()), 4), round(float(lo), 4), round(float(hi), 4)
def toks(s): return set(re.findall(r"\w+", s.lower()))
def feats(opts):
    L = np.array([len(o) for o in opts], float); z = (L - L.mean()) / (L.std() + 1e-9)
    rk = np.array([1 + (L > l).sum() for l in L]); ab = np.array([1.0 if ABS.search(o) else 0.0 for o in opts])
    T = [toks(o) for o in opts]
    jc = np.array([np.mean([len(T[i] & T[j]) / max(1, len(T[i] | T[j])) for j in range(4) if j != i]) for i in range(4)])
    return np.c_[z, rk, (rk == 1).astype(float), ab, jc]
out = {}
for ds in DS:
    it0 = json.load(open("results/Qwen2.5-7B-Instruct_%s.json" % ds))["items"]; n = len(it0)
    gold = np.array([x["gold"] for x in it0]); F = np.array([feats(x["opts"]) for x in it0])
    y = np.zeros((n, 4)); y[np.arange(n), gold] = 1
    cv = {"length_only": np.zeros(n), "full": np.zeros(n)}
    for tr, te in KFold(5, shuffle=True, random_state=2211).split(np.arange(n)):
        for name, cols in (("length_only", [0, 1, 2]), ("full", [0, 1, 2, 3, 4])):
            clf = LogisticRegression(max_iter=1000).fit(F[tr][:, :, cols].reshape(-1, len(cols)), y[tr].ravel())
            s = clf.decision_function(F[te][:, :, cols].reshape(-1, len(cols))).reshape(-1, 4)
            cv[name][te] = (s.argmax(1) == gold[te])
    out[ds] = {"n": n, "longest_rule": ci([int(np.argmax([len(o) for o in x["opts"]]) == x["gold"]) for x in it0]),
               "logit_length_only": ci(cv["length_only"]), "logit_full": ci(cv["full"]), "models": {}}
    print("==", ds, "n=", n, "longest", out[ds]["longest_rule"], "logit_len", out[ds]["logit_length_only"], "logit_full", out[ds]["logit_full"])
    for m, d in MS:
        D = json.load(open("%s/%s_%s.json" % (d, m, ds))); it = D["items"]; P = json.load(open("post3cpu/%s.json" % m))
        key = D["data"].split("/")[-1]
        if key not in P: key = [k for k in P if ds.split("_")[0].lower() in k.lower() and (ds.split("_")[1] in k if "_" in ds else True)][0] if "_" in ds else [k for k in P if "cyber" in k.lower()][0]
        q = np.array(P[key]["A"]["C_items"]).mean(1); assert len(q) == len(it) == n
        lens = [[len(o) for o in x["opts"]] for x in it]
        Lc = np.array([int(np.argmax(l) == x["gold"]) for l, x in zip(lens, it)], float); r = {}
        r["qfree_A"] = ci(q); r["longest"] = ci(Lc); r["diff_q_minus_longest"] = ci(q - Lc)
        rank = np.array([1 + sum(v > l[x["gold"]] for v in l) for l, x in zip(lens, it)])
        r["by_key_length_rank"] = {int(k): [int((rank == k).sum())] + list(ci(q[rank == k])) for k in (1, 2, 3, 4) if (rank == k).sum() >= 5}
        sp = np.array([(max(l) - min(l)) / np.mean(l) for l in lens]); mk = sp <= 0.15
        r["length_uninformative"] = [int(mk.sum())] + (list(ci(q[mk])) if mk.sum() >= 5 else [])
        R = np.array([[x["R%d" % k]["pred"] == x["R%d" % k]["gold"] for k in range(4)] for x in it], int)
        cn = np.array([x["C"]["pub"] > np.mean(x["C"]["alts"]) for x in it], int)
        r["p1"] = cq(R); r["p4"] = float(binomtest(int(cn.sum()), n, 0.5, alternative="greater").pvalue); r["canon_share"] = float(cn.mean())
        out[ds]["models"][m] = r
        print(m, json.dumps(r))
    for h in ("p1", "p4"):
        ad = holm(np.array([out[ds]["models"][m][h] for m, _ in MS]))
        for (m, _), a in zip(MS, ad): out[ds]["models"][m][h + "_holm5"] = float(a)
        print(ds, h, "raw", [round(out[ds]["models"][m][h], 4) for m, _ in MS], "holm5", np.round(ad, 4).tolist())
json.dump(out, open("post3cpu/d3_results.json", "w"), indent=1)
