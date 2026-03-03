#!/usr/bin/env python3
"""
PM Prioritizer — Feature scoring using RICE, ICE, and MoSCoW frameworks.
"""

import json
import csv
import os
import sys
from dataclasses import dataclass, field, asdict
from typing import Optional
from datetime import datetime


@dataclass
class Feature:
    name: str
    description: str = ""
    # RICE fields
    reach: Optional[float] = None       # users/period
    impact: Optional[float] = None      # 0.25 / 0.5 / 1 / 2 / 3
    confidence: Optional[float] = None  # % as decimal (0–1)
    effort: Optional[float] = None      # person-weeks
    # ICE fields
    ice_impact: Optional[float] = None  # 1–10
    ice_confidence: Optional[float] = None  # 1–10
    ice_ease: Optional[float] = None    # 1–10
    # MoSCoW
    moscow: Optional[str] = None        # Must/Should/Could/Won't

    @property
    def rice_score(self) -> Optional[float]:
        if all(v is not None for v in [self.reach, self.impact, self.confidence, self.effort]):
            if self.effort == 0:
                return None
            return round((self.reach * self.impact * self.confidence) / self.effort, 2)
        return None

    @property
    def ice_score(self) -> Optional[float]:
        if all(v is not None for v in [self.ice_impact, self.ice_confidence, self.ice_ease]):
            return round((self.ice_impact * self.ice_confidence * self.ice_ease) / 10, 2)
        return None


def clear():
    os.system("clear" if os.name == "posix" else "cls")


def divider(char="─", width=60):
    print(char * width)


def header(title: str):
    divider("═")
    print(f"  {title}")
    divider("═")


def prompt_float(label: str, min_val: float, max_val: float) -> float:
    while True:
        try:
            val = float(input(f"  {label} [{min_val}–{max_val}]: ").strip())
            if min_val <= val <= max_val:
                return val
            print(f"  ✗ Enter a value between {min_val} and {max_val}")
        except ValueError:
            print("  ✗ Invalid number")


def prompt_choice(label: str, choices: list[str]) -> str:
    options = " / ".join(f"[{c}]" for c in choices)
    while True:
        val = input(f"  {label} {options}: ").strip().capitalize()
        if val in choices:
            return val
        print(f"  ✗ Choose one of: {', '.join(choices)}")


def score_rice(feature: Feature) -> Feature:
    print("\n  RICE: Reach · Impact · Confidence · Effort\n")
    print("  Reach     → estimated users affected per quarter")
    feature.reach = prompt_float("Reach (users/quarter)", 0, 1_000_000)

    print("\n  Impact    → 3=massive, 2=high, 1=medium, 0.5=low, 0.25=minimal")
    feature.impact = prompt_float("Impact", 0.25, 3)

    print("\n  Confidence → how sure are you? (0–100%)")
    feature.confidence = prompt_float("Confidence (%)", 0, 100) / 100

    print("\n  Effort    → total person-weeks to ship")
    feature.effort = prompt_float("Effort (person-weeks)", 0.1, 520)

    return feature


def score_ice(feature: Feature) -> Feature:
    print("\n  ICE: Impact · Confidence · Ease  (each 1–10)\n")
    feature.ice_impact = prompt_float("Impact", 1, 10)
    feature.ice_confidence = prompt_float("Confidence", 1, 10)
    feature.ice_ease = prompt_float("Ease", 1, 10)
    return feature


def score_moscow(feature: Feature) -> Feature:
    print("\n  MoSCoW: classify this feature\n")
    print("  Must   → critical, non-negotiable")
    print("  Should → important but not vital")
    print("  Could  → nice to have")
    print("  Wont   → explicitly excluded for now")
    feature.moscow = prompt_choice("Category", ["Must", "Should", "Could", "Wont"])
    return feature


def display_features(features: list[Feature]):
    if not features:
        print("\n  No features yet.\n")
        return

    divider()
    print(f"  {'#':<3} {'Feature':<22} {'RICE':>8} {'ICE':>8} {'MoSCoW':<10}")
    divider()

    sorted_feats = sorted(
        features,
        key=lambda f: (f.rice_score or 0),
        reverse=True
    )

    moscow_order = {"Must": 0, "Should": 1, "Could": 2, "Wont": 3, None: 4}

    for i, f in enumerate(sorted_feats, 1):
        rice = str(f.rice_score) if f.rice_score is not None else "—"
        ice = str(f.ice_score) if f.ice_score is not None else "—"
        moscow = f.moscow or "—"
        name = f.name[:21] + "…" if len(f.name) > 22 else f.name
        print(f"  {i:<3} {name:<22} {rice:>8} {ice:>8} {moscow:<10}")

    divider()


def export_csv(features: list[Feature]):
    if not features:
        print("\n  No features to export.\n")
        return
    filename = f"pm_features_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Name", "Description", "RICE Score", "ICE Score", "MoSCoW",
                         "Reach", "Impact", "Confidence", "Effort",
                         "ICE Impact", "ICE Confidence", "ICE Ease"])
        for feat in features:
            writer.writerow([
                feat.name, feat.description,
                feat.rice_score, feat.ice_score, feat.moscow,
                feat.reach, feat.impact, feat.confidence, feat.effort,
                feat.ice_impact, feat.ice_confidence, feat.ice_ease
            ])
    print(f"\n  ✓ Exported to {filename}\n")


def export_json(features: list[Feature]):
    if not features:
        print("\n  No features to export.\n")
        return
    filename = f"pm_features_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    data = []
    for f in features:
        d = asdict(f)
        d["rice_score"] = f.rice_score
        d["ice_score"] = f.ice_score
        data.append(d)
    with open(filename, "w") as f:
        json.dump(data, f, indent=2)
    print(f"\n  ✓ Exported to {filename}\n")


def add_feature(features: list[Feature]):
    header("Add Feature")
    name = input("  Feature name: ").strip()
    if not name:
        print("  ✗ Name cannot be empty.")
        return
    desc = input("  Short description (optional): ").strip()
    feature = Feature(name=name, description=desc)

    print("\n  Which frameworks do you want to apply?")
    print("  [1] RICE only")
    print("  [2] ICE only")
    print("  [3] MoSCoW only")
    print("  [4] All three")
    print("  [5] RICE + MoSCoW")

    choice = input("\n  Choice: ").strip()

    if choice in ("1", "4", "5"):
        feature = score_rice(feature)
    if choice in ("2", "4"):
        feature = score_ice(feature)
    if choice in ("3", "4", "5"):
        feature = score_moscow(feature)

    features.append(feature)
    print(f"\n  ✓ '{name}' added.")
    if feature.rice_score:
        print(f"  RICE score: {feature.rice_score}")
    if feature.ice_score:
        print(f"  ICE score:  {feature.ice_score}")
    if feature.moscow:
        print(f"  MoSCoW:     {feature.moscow}")
    print()


def main():
    features: list[Feature] = []

    while True:
        clear()
        header("PM Prioritizer")
        print("  Frameworks: RICE · ICE · MoSCoW\n")
        display_features(features)
        print("  [a] Add feature")
        print("  [e] Export CSV")
        print("  [j] Export JSON")
        print("  [q] Quit")
        divider()

        cmd = input("  > ").strip().lower()

        if cmd == "a":
            add_feature(features)
            input("  Press Enter to continue...")
        elif cmd == "e":
            export_csv(features)
            input("  Press Enter to continue...")
        elif cmd == "j":
            export_json(features)
            input("  Press Enter to continue...")
        elif cmd == "q":
            print("\n  Goodbye.\n")
            sys.exit(0)


if __name__ == "__main__":
    main()
