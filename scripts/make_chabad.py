#!/usr/bin/env python3
"""Build Resources/chabad.json: Chabad.org Interactive Torah Trainer links for
full-parsha aliyot, keyed by Hebcal parsha name and aliyah n ("1"…"7", "M").

Chabad's trainer (aid 1771208) lists each of the 54 parshiyot with seven
"Portion" nodes and no maftir or combined-parsha entries. Its IDs (from
Co.Page.TrainerData on the trainer page, checked Dec 2026) are sequential:
  book    = 1351 + book index
  parsha  = 32818 + parsha index (0…53)
  portion = PORTION_BASE[k] + parsha index
  version = 162 + 7 * parsha index + k   (reader Chayim B. Alevsky)

Combined weeks and maftir link to the standalone parsha portion containing the
aliyah's first verse, using Hebcal's standalone full-kriyah aliyot from
readings.json. Special maftirs (those with a "reason") get no link at runtime.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "TorahReadings", "Resources")

PARSHIYOT = [  # Hebcal names, canonical order
    "Bereshit", "Noach", "Lech-Lecha", "Vayera", "Chayei Sara", "Toldot", "Vayetzei",
    "Vayishlach", "Vayeshev", "Miketz", "Vayigash", "Vayechi",
    "Shemot", "Vaera", "Bo", "Beshalach", "Yitro", "Mishpatim", "Terumah", "Tetzaveh",
    "Ki Tisa", "Vayakhel", "Pekudei",
    "Vayikra", "Tzav", "Shmini", "Tazria", "Metzora", "Achrei Mot", "Kedoshim", "Emor",
    "Behar", "Bechukotai",
    "Bamidbar", "Nasso", "Beha'alotcha", "Sh'lach", "Korach", "Chukat", "Balak", "Pinchas",
    "Matot", "Masei",
    "Devarim", "Vaetchanan", "Eikev", "Re'eh", "Shoftim", "Ki Teitzei", "Ki Tavo",
    "Nitzavim", "Vayeilech", "Ha'azinu", "Vezot Haberakhah",
]
BOOK_STARTS = {0: 1351, 12: 1352, 23: 1353, 33: 1354, 43: 1355}  # first parsha index -> book id
PORTION_BASE = [32883, 32937, 32991, 33045, 33099, 33153, 33207]


def book_id(i):
    return BOOK_STARTS[max(k for k in BOOK_STARTS if k <= i)]


def fragment(i, k):
    return (f"0=32494&1={book_id(i)}&2={32818 + i}"
            f"&3={PORTION_BASE[k] + i}&4=v{162 + 7 * i + k}")


def cv(s):
    c, v = s.split(":")
    return (int(c), int(v))


def main():
    shabbatot = json.load(open(os.path.join(RES, "readings.json")))["shabbatot"]
    index = {p: i for i, p in enumerate(PARSHIYOT)}

    # Standalone portion ranges, from Hebcal's own full-kriyah aliyot.
    ranges = {}
    for s in shabbatot:
        if s["parsha"] in index and s.get("full"):
            ranges.setdefault(s["parsha"], [
                (a["book"], cv(a["b"]), cv(a["e"])) for a in s["full"] if a["n"] != "M"])

    def locate(names, a):
        start = cv(a["b"])
        for name in names:
            for k, (book, b, e) in enumerate(ranges.get(name, [])):
                if book == a["book"] and b <= start <= e:
                    return fragment(index[name], k)
        return None

    out = {}
    for p, i in index.items():  # every parsha: portions map 1:1
        out[p] = {str(k + 1): fragment(i, k) for k in range(7)}
    problems = []
    for s in shabbatot:
        names = s["parsha"].split("-") if s["parsha"] not in index else [s["parsha"]]
        if s["parsha"] not in index and not all(n in index for n in names):
            # e.g. "Lech-Lecha" is a single parsha; anything else unknown is a holiday
            continue
        entry = out.setdefault(s["parsha"], {})
        for a in s.get("full") or []:
            if a.get("reason") and not a["reason"].startswith("some sources"):
                continue  # special maftir: no Chabad recording
            if a["n"] == "M" or len(names) > 1:
                f = locate(names, a)
                if f is None:
                    problems.append(f'{s["date"]} {s["parsha"]} {a["n"]}')
                    continue
                if entry.get(a["n"], f) != f:
                    problems.append(f'{s["date"]} {s["parsha"]} {a["n"]} differs by year')
                entry[a["n"]] = f
    missing = [n for n in index if n not in ranges]
    json.dump({
        "source": "Chabad.org Interactive Torah Trainer",
        "url": "https://www.chabad.org/library/howto/trainer_cdo/aid/1771208/jewish/Interactive-Torah-Trainer.htm",
        "reader": "Chayim B. Alevsky",
        "aliyot": out,
    }, open(os.path.join(RES, "chabad.json"), "w"), indent=1, ensure_ascii=False, sort_keys=True)
    print(f"{len(out)} parshiyot; no standalone ranges for: {missing}")
    print("problems:", problems or "none")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
