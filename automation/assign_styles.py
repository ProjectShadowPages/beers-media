"""Assign balanced, rotating styles to items in schedule order (writes "style" into JSONs)."""
import json, sys, random
BG=["blur","split","panel"]; AL=["center","left"]; HD=["logo-left","logo-right"]
OR=["profile-first","facts-first"]; MO=["in","panr","out","panl"]; HY=[0.46,0.40,0.50]
PA=[1.0,0.92,1.08,0.96,1.04]; BF=[True,False]
TR=[["fade","slideleft","dissolve"],["smoothup","fadeblack","wipeleft"],["circleopen","fade","slideup"],["dissolve","smoothleft","fadeblack"]]
def run(prefix, slugs, offset):
    for k, slug in enumerate(slugs):
        i = k + offset
        p = f"{prefix}{slug}.json"; c = json.load(open(p))
        nf = len(c["facts"])
        st = {"bg": BG[i % 3], "align": AL[(i // 2) % 2], "header": HD[(i + 1) % 2 if i % 4 < 2 else i % 2],
              "order": OR[(i // 2) % 2], "motion": MO[i % 4], "hook_y": HY[(i + 1) % 3], "pace": PA[i % 5],
              "big_first": BF[(i // 3) % 2], "trans": TR[i % 4], "nfacts": nf, "fact_order": ["as-is", "reverse", "middle-first"][i % 3],
              "seed": 1000 + i * 7}
        c["style"] = st; json.dump(c, open(p, "w"), ensure_ascii=False, indent=1)
        print(slug.ljust(24), st["bg"], st["align"], st["header"], st["order"], st["motion"], st["nfacts"], "/", nf, st["pace"])
if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2].split(","), int(sys.argv[3]))
