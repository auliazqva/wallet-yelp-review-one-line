#!/usr/bin/env python3
"""Your Wallet's One-Line Yelp Review of Your Spending.

Workshop: >=14 candidates scored on wallet's-eye voice, star-rating
energy, one concrete spending detail (specific amount / item / time),
a twist in the second beat, Yelp-review flavour, and originality.
Stock tropes (empty again, on a diet, moths, cobwebs, dust) are
penalised unless freshly twisted. Winner must be one English line,
1-199 characters (kit gate), and is written to /output/entry.txt.
"""
import os
import re

MAX_CHARS = 199

CANDIDATES = [
    # Physical wallet's-eye: sat on in the back pocket all day.
    "★☆☆☆☆ He financed a $1,899 massage chair for his posture, then sat on me eight hours a day and blamed me for his back pain.",
    # Impulse-buy book + rush shipping; receipt as the only page read.
    "★☆☆☆☆ He bought \"Stop Impulse Buying\" for $25 at 1:47 a.m., paid $12 rush shipping, and I'm still holding the receipt—the only page he's finished.",
    # 2 a.m. impulse buy; wallet never got a vote.
    "★☆☆☆☆ At 2:13 a.m. he paid $59 for a light-up toilet seat, then whispered \"we needed this\" like I had voted.",
    # Emergency bill raided weekly.
    "★☆☆☆☆ He keeps an emergency $20 folded behind my loyalty cards, which is adorable, because every Friday is apparently an emergency involving tacos.",
    # Splurge vs. petty cheapness contrast.
    "★☆☆☆☆ Management is awful: $212 on \"limited\" sneakers, then he asks the cashier if the $0.10 bag can be waived.",
    # Wallet inventory: receipts, unused gym card, raided emergency bill.
    "★☆☆☆☆ Ambience: 38 receipts, a gym card unused since March, and a $20 \"emergency\" bill he raids every Friday for bubble tea. Would not sit in this pocket again.",
    # Subscription never opened.
    "★☆☆☆☆ He pays $14.99 a month for cloud storage to back up 9,000 screenshots of things he meant to buy cheaper later.",
    # Tip to impress, then rent.
    "★☆☆☆☆ He tipped $20 to impress a date, then asked me—holding $6 and a bus pass—to somehow make rent feel \"handled.\"",
    # Loyalty cards carried, never used.
    "★☆☆☆☆ Would not recommend: he keeps 47 loyalty cards and $3 in expired coupons in me, then pays full price because \"points are for quitters.\"",
    # Meditation app opened only to cancel.
    "★☆☆☆☆ He tipped the barista $5 for spelling his name wrong, then asked me to cover a $19.99 meditation app he opens only to cancel it.",
    # Haunted-doll auction at 2 a.m.
    "★☆☆☆☆ Check-in was rough: stuffed with 27 receipts, sat on for six hours, then opened at 2 a.m. to fund a $63 bid on a haunted doll.",
    # Fitness app + gym card as passport.
    "★☆☆☆☆ He pays $11.99 a month for a fitness app and carries the gym card inside me like a passport to a country he'll never visit.",
    # Budget planner irony.
    "★☆☆☆☆ He paid $42 for a leather \"budget planner,\" then asked me to hold the receipt so the purchase wouldn't count this month.",
    # Crypto dip + lattes, two-star mercy.
    "★★☆☆☆ Two stars because he lets me rest on Sundays; the other six days it's $9 lattes and \"this crypto dip is different.\"",
    # Avocado toast, then coin hunt.
    "★☆☆☆☆ Food was fine, service awful: $18 avocado toast, then he searched my folds for coins to avoid breaking a $20, like I run a bank.",
    # Stock-trope control candidate (expected to be penalised).
    "★☆☆☆☆ One star: I'm empty again, full of cobwebs and moths, and he never puts money in me anymore.",
]

STOCK_TROPES = ["empty again", "on a diet", "moths", "cobwebs", "dust",
                "starving", "feed me", "avocado toast", "lattes"]
# Physical wallet experience only the wallet itself could report.
PHYSICAL = ["sat on", "my folds", "pocket", "holding", "stuffed",
            "inside me", "behind my", "in me"]
YELP_TERMS = ["would not", "service", "management", "ambience",
              "check-in", "recommend", "stars", "return"]
TWIST_TERMS = ["then", "still", "only", "blamed", "like i", "apparently",
               "somehow", "because", "yet"]
SPECIFIC_NOUNS = ["massage chair", "toilet seat", "receipt", "loyalty",
                  "gym card", "sneakers", "tacos", "bubble tea",
                  "meditation app", "haunted doll", "budget planner",
                  "lattes", "avocado toast", "bus pass", "passport",
                  "cloud storage", "screenshots", "barista"]


def score(line: str) -> float:
    """Score one candidate; higher is sharper. Invalid lines score -inf."""
    if not (1 <= len(line) <= MAX_CHARS) or "\n" in line or not line.strip():
        return float("-inf")
    low = line.lower()
    s = 0.0
    # Star-rating energy (Yelp signature).
    if "★" in line:
        s += 3.0
    # Wallet's-eye voice: first person from inside the pocket.
    s += 2.0 * min(len(re.findall(r"\b(i|me|my|i'm)\b", low)), 3)
    # Concrete spending detail: dollar amounts and other numerals.
    s += 2.5 * min(len(re.findall(r"\$[\d,]+(?:\.\d+)?", line)), 2)
    s += 1.0 * min(len(re.findall(r"\b\d+(?::\d+)?\b", line)), 3)
    # Specific, only-a-wallet-would-know nouns.
    s += 1.5 * sum(1 for n in SPECIFIC_NOUNS if n in low)
    # Yelp-review flavour.
    s += 1.0 * sum(1 for t in YELP_TERMS if t in low)
    # Second-beat twist.
    s += 1.2 * sum(1 for t in TWIST_TERMS if t in low)
    # Physical wallet's-eye experience (sat on, stuffed, holding receipts).
    s += 1.5 * min(sum(1 for t in PHYSICAL if t in low), 2)
    # Quoted owner-speak adds voice.
    if '"' in line:
        s += 1.0
    # Length sweet spot: enough room for setup + twist, not bloated.
    if 110 <= len(line) <= 175:
        s += 2.0
    elif len(line) < 80:
        s -= 2.0
    # Penalise stock wallet tropes.
    s -= 4.0 * sum(1 for t in STOCK_TROPES if t in low)
    return s


def pick_winner(candidates):
    """Return (line, score) for the highest-scoring valid candidate."""
    ranked = sorted(((score(c), c) for c in candidates),
                    key=lambda p: p[0], reverse=True)
    best_score, best = ranked[0]
    assert best_score != float("-inf"), "no valid candidate"
    assert 1 <= len(best) <= MAX_CHARS and "\n" not in best
    return best, best_score, ranked


def main() -> None:
    winner, best_score, ranked = pick_winner(CANDIDATES)
    for sc, line in ranked:
        print(f"{sc:6.1f}  {len(line):3d} chars  {line}")
    print(f"\nWinner ({len(winner)} chars, score {best_score:.1f}): {winner}")
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(winner)


if __name__ == "__main__":
    main()
