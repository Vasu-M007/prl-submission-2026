"""Checks every number in the text of manuscript.tex, highlights.txt and the added sections of supplement.tex against the
values recomputed from the raw answers, and checks that no decimal number of the main text is left unchecked.
Usage (repository root): .venv/bin/python paper/prl/scripts/verify.py"""
import json, re, sys
from decimal import Decimal, ROUND_HALF_UP
D = "paper/prl/"; N = json.load(open(D + "scripts/prl_numbers.json")); T = json.load(open(D + "scripts/prl_tests.json"))
norm = lambda s: re.sub(r"\s+", " ", re.sub(r"(?<!\\)%.*", "", s)).replace("$-$", "-")
tex = norm(open(D + "manuscript.tex").read()); sup = norm(open(D + "supplement.tex").read()); M = ("IVL", "7B", "32B", "GEM"); bad, n, used = [], 0, []


def r(v): q = Decimal(repr(round(float(v), 6))).quantize(Decimal("0.01"), ROUND_HALF_UP); return f"{q:.2f}".replace("-0.00", "0.00")


def ok(c, w):
    global n
    n += 1
    if not c: bad.append(w)


def claim(s, *v, where=None):
    s = norm(s.format(*[x if isinstance(x, str) else r(x) for x in v])); w = where or tex; ok(s in w, "text: " + s)
    if where is None: used.append(s)


g = lambda k, i=0: N[k][i] if isinstance(N[k], list) else N[k]
ci = lambda e: f"{r(e[0])} [{r(e[1])}, {r(e[2])}]"
lo = lambda ks: min(g(k) for k in ks); hi = lambda ks: max(g(k) for k in ks)
W = {"IVL": "InternVL", "7B": "Qwen 7B", "32B": "Qwen 32B", "GEM": "Gemma"}
P = [t for t in T if t["passed"]]; H = [t for t in P if t["p_holm"] < 0.05]
best = lambda m, f, name: next(t for t in T if t["model"] == W[m] and t["format"] == f and t["test"].startswith(name))
# abstract, statistics
ok(len(T) == 94 and len(P) == 77 and len(H) == 77, "94/77/77"); claim("Of 94 tests fixed before their data were collected, 77 passed, and all 77 survive correction over the whole set")
claim("pooled all 94 tests"); claim("Of these tests, 77 passed their own rule, and all 77 remain significant at a family-wise error rate of 0.05 (largest adjusted $p={}$)", f"{max(t['p_holm'] for t in P):.3f}"); claim("including the 17 that failed")
ok(all(N[f"P1|{m}|{f}|n"] == 600 and N[f"P1|{m}|{f}|grids"] == 60 for m in M for f in ("text", "image")), "600 items, 60 grids"); claim("$\\Delta_{{\\mathrm{{addr}}}}$ is at least 0.10")
# 4.1
S = lambda m, k: g(f"P1|{m}|text|stale|{k}")
claim("the stale share rises from {} to {} in InternVL, from {} to {} in Qwen 7B, from {} to {} in Qwen 32B, and from {} to {} in Gemma", *[S(m, k) for m in M for k in (1, 5)])
claim("the correct answer in only {} and {} of the text items", g("P1|IVL|text|acc|3"), g("P1|7B|text|acc|3")); ok(N["P1|IVL|text|acc|3"][2] < 1 / 9 and N["P1|7B|text|acc|3"][2] < 1 / 9, "below chance")
ok(min(N[f"P1|{m}|text|readback"] for m in M) >= 0.99 and r(min(N[f"P1|{m}|image|readback"] for m in M)) == "0.90", "readback"); claim("an accuracy of at least 0.99 in text and 0.90 with images")
rp = [f"P8|{m}|text|repaints" for m in M]; df = [f"P8|{m}|text|diff" for m in M]; claim("the stale share in text is only {} to {}, which is {} to {} below the share after three swaps", lo(rp), hi(rp), lo(df), hi(df))
# 4.2
claim("where the stale share falls from {} to {}", g("KO|32B|image|none|stale"), g("KO|32B|image|queried_hidden|stale"))
arm = [(m, f) for m in M for f in ("text", "image") if f"KO|{m}|{f}|question|swaps_hidden|stale" in N]; q = lambda f: [f"KO|{m}|{x}|question|swaps_hidden|stale" for m, x in arm if x == f]
claim("it leaves {} to {} of the text answers and {} to {} of the image answers stale", lo(q("text")), hi(q("text")), lo(q("image")), hi(q("image")))
for m, f in arm:
    b = g(f"KO|{m}|{f}|none|stale"); ok(g(f"KO|{m}|{f}|codelist|queried_hidden|stale") < 0.25 * b and g(f"KO|{m}|{f}|question|queried_hidden|stale") > 0.75 * b, f"codes read {m} {f}")
for m in M:
    for f in ("text", "image"):
        if f"KO|{m}|{f}|none|stale" in N: ok(abs(g(f"KO|{m}|{f}|control_hidden|stale") - g(f"KO|{m}|{f}|none|stale")) < 0.05, "uninvolved entry"); ok(g(f"KO|{m}|{f}|correct_hidden|acc") < 0.6 * g(f"KO|{m}|{f}|none|acc"), f"correct entry {m} {f}")
a = [t["model"] for t in T if t["test"].startswith("Accuracy, queried minus control entry hidden from all later") and not t["passed"]]; ok(a == ["Gemma"], "failed test in 4.2")
hw = max((N[k][2] - N[k][1]) / 2 for k in N if k.startswith("KO|") and k.endswith("|stale")); ok(hw <= 0.05, f"half-width {hw}")
# 4.3
claim("effects between {} [0.08, 0.19] in InternVL and {} [0.72, 0.84] in Gemma", best("IVL", "text", "Address")["est"], best("GEM", "text", "Address")["est"])
ok(ci([best("IVL", "text", "Address")[k] for k in ("est", "lo", "hi")]) == "0.13 [0.08, 0.19]" and ci([best("GEM", "text", "Address")[k] for k in ("est", "lo", "hi")]) == "0.78 [0.72, 0.84]", "address CIs")
d = [t["est"] for t in T if t["test"].startswith("Stale share, source with an unmoved")]; claim("which adds {} to {} stale answers in every condition", min(d), max(d)); ok(all(t["passed"] for t in T if t["test"].startswith("Stale share, source with an unmoved")), "default")
c = {f: [t["est"] for t in T if t["test"].startswith("Accuracy of 3-swap") and t["format"] == f] for f in ("text", "image")}; claim("by {} to {} in text and by {} to {} with images", min(c["text"]), max(c["text"]), min(c["image"]), max(c["image"]))
claim("InternVL passes the address test with {}", ci([best("IVL", "image", "Address")[k] for k in ("est", "lo", "hi")])); L = lambda m: max(N[f"P12|{m}|window"], key=lambda l: N[f"P12|{m}|image|cont|{l}"][0])
claim("the color of the source is transferred ({}) and the address is not", ci(N[f"P12|7B|image|cont|{L('7B')}"])); claim("In Gemma, both are transferred at the same layer ({} and {})", g(f"P12|GEM|image|addr|{L('GEM')}"), g(f"P12|GEM|image|cont|{L('GEM')}"))
l = max((k for k in range(40) if f"P12W|7B|image|addr|{k}" in N), key=lambda k: N[f"P12W|7B|image|addr|{k}"][0]); claim("the address effect is {} and no color is transferred ({})", ci(N[f"P12W|7B|image|addr|{l}"]), ci(N[f"P12W|7B|image|cont|{l}"]))
# 4.4
claim("follow the position that the source had read in {}, {}, and {} of the informative items and the tag in {}, {}, and {}", *[g(f"TAG|{m}|{k}") for k in ("pos", "name") for m in M[:3]]); claim("neither prevails, and {} of the answers repeat", g("TAG|GEM|at_content"))
tg = [N[f"SC|{m}|tag"] for m in M]; claim("(effects between {} and {})", min(t[0] for t in tg), max(t[0] for t in tg)); ok(all(t[2] < 0.05 for t in tg[:3]) and tg[3][2] >= 0.05, "margin"); claim("the margin of 0.05 that was fixed"); claim("where the upper limit is {}", tg[3][2])
claim("receives {} of its answers compared with {} under the control", N["SC|IVL|role|s0"], N["SC|IVL|role|sf"]); claim("gains answers in Qwen 7B ({} compared with {}) and Qwen 32B ({} compared with {})", *[N[f"SC|{m}|pos|{s}"] for m in ("7B", "32B") for s in ("s0", "sf")])
claim("color of the source in {} of the answers with either source", N["SC|GEM|content|s0"]); ok(r(N["SC|GEM|content|s0"]) == r(N["SC|GEM|content|sf"]), "either source")
ok(all(N[f"SC|{m}|reg_shape"][1] > 0 and N[f"SC|{m}|reg_pos"][1] <= 0 for m in M) and [m for m in M if N[f"SC|{m}|reg_role"][1] > 0] == ["IVL"], "shape in all, place in none, role in InternVL"); ok(all(N[f"SC|{m}|n"] == 400 for m in M), "200 pairs")
# 4.5
pv = [f"OU|{m}|text|partner" for m in M]; claim("{} to {} of the answers about the feature that did not move", lo(pv), hi(pv)); ok(r(max(N[f"OU|{m}|text|other"] for m in M)) == "0.01", "other"); claim("compared with at most 0.01 for any other wrong value")
ok(min(N[f"OU|{m}|text|readback"] for m in M) >= 0.99 and r(lo([f"OU|{m}|probe_no" for m in M])) == "0.94", "probe"); claim("(at least 0.99), and they state in at least 0.94 of the cases")
bl = {m: best(m, "text", "Partner's address") for m in M}; claim("by {} in InternVL, {} in Qwen 7B, {} in Qwen 32B, and {} in Gemma (99\\% CIs)", *[ci([bl[m][k] for k in ("est", "lo", "hi")]) for m in M])
im = [f"OU|{m}|image|partner" for m in ("IVL", "32B", "GEM")]; claim("over-update in {} to {} of the items. Qwen 7B rarely updates even the feature that moved ({})", lo(im), hi(im), g("OU|7B|image|moved"))
# 4.6
claim("correct in only {} (InternVL), {} (Qwen 7B), and {} (Gemma) of the text items", *[g(f"J|{m}|text|tile") for m in ("IVL", "7B", "GEM")]); claim("correct in both fields in {}, {}, and {}", *[g(f"J|{m}|text|two") for m in ("IVL", "7B", "GEM")])
claim("InternVL (from {} to {}) and Gemma (from {} to {}) but increase them in Qwen 7B (from {} to {})", *[N[f"T|{m}|text|{k}"] for m in ("IVL", "GEM", "7B") for k in ("one", "two")])
# 4.7
G = lambda a, b, ms=M: [f"GEN|{m}|{a}|{b}" for m in ms]
claim("{} to {} of the text answers and {} to {} of the image answers are stale", lo(G("global", "text|stale")), hi(G("global", "text|stale")), lo(G("global", "image|stale")), hi(G("global", "image|stale"))); claim("the stale share after three swaps is {} to {}", lo(G("photo", "image|stale")), hi(G("photo", "image|stale")))
claim("objects in boxes ({} to {}) and with photographs in colored frames ({} to {} in text)", lo(G("boxes", "text|partner")), hi(G("boxes", "text|partner")), lo(G("frames", "text|partner")), hi(G("frames", "text|partner")))
claim("frequent in InternVL ({}) and Qwen 32B ({}) but rare in Qwen 7B ({}) and Gemma ({})", *[g(f"GEN|{m}|clevr|partner") for m in ("IVL", "32B", "7B", "GEM")]); claim("only Qwen 7B makes them ({})", g("GEN|7B|people|text|partner"))
claim("from {} to {} in InternVL and from {} to {} in Qwen 7B (40 text items each)", N["GEN|IVL|written|text"][0], N["GEN|IVL|written|text"][1], N["GEN|7B|written|text"][0], N["GEN|7B|written|text"][1])
# 5
claim("lowered the stale share from {} to {}, but accuracy rose only from {} to {}, and reading of unchanged grids fell from {} to {}", *[N[f"LVR|{a}|{k}"] for k in ("stale", "acc", "readback") for a in ("none", "own")]); claim("Average latents ({}) or latents from another grid ({})", N["LVR|mean|stale"], N["LVR|other|stale"])
claim("change the stale share by {} and the accuracy on unchanged grids by {}", ci(N["LVR|stale: own - none"]), ci(N["LVR|readback: own - none"]), where=sup); claim("the average latent is {}", ci(N["LVR|stale: own - mean"]), where=sup); claim("in 0.93 to 0.95 of the cases", where=sup)
ok({r(N[f"SC|{m}|readback"]) for m in M} == {"0.93", "0.94", "0.95"}, "scene readback"); claim("(160 grids, 960 items per format and condition)", where=sup); ok(all(N[f"J|{m}|text|n"] == 960 for m in ("IVL", "7B", "GEM")), "960")
# Fig. 1b
f1 = open(D + "figs/fig1.tex").read(); ok(f"stale {r(g('KO|IVL|text|none|stale'))} $\\to$ {r(g('KO|IVL|text|queried_hidden|stale'))}" in f1 and f"stale {r(g('KO|IVL|text|none|stale'))} $\\to$ {r(g('KO|IVL|text|swaps_hidden|stale'))}" in f1, "Fig. 1")
# coverage: every decimal number of the running text must lie inside a checked claim
body = tex.split("\\section{Introduction}")[1].split("\\bibliographystyle")[0]; body = re.sub(r"\\begin\{(table\*?|figure\*?)\}.*?\\end\{\1\}", " ", body)
for s in used: body = body.replace(s, " ")
left = [body[max(0, m.start() - 40):m.end() + 25] for m in re.finditer(r"(?<![\d.])\d\.\d\d+", re.sub(r"Section~\d\.\d", "", body))]
for x in left: bad.append("not covered by a check: ..." + x)
print(f"{n - len([b for b in bad if not b.startswith('not covered')])} of {n} checks pass; {len(left)} numbers without a check"); [print("  ", b) for b in bad]; sys.exit(bool(bad))
