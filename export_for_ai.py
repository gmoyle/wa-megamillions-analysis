import json
import csv
import os
from collections import Counter, defaultdict
from statistics import mean
from datetime import datetime

INPUT_FILE = "wa_megamillions_cleaned.json"
OUT_DIR = "lottery_ai_export"

os.makedirs(OUT_DIR, exist_ok=True)

def load_data():
    with open(INPUT_FILE, "r") as f:
        return json.load(f)


def export_draws_csv(draws):
    path = os.path.join(OUT_DIR, "draws.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["draw_date","n1","n2","n3","n4","n5","mega_ball"]) 
        for d in draws:
            n = sorted(d["numbers"])  # ensure sorted
            w.writerow([d["draw_date"], n[0], n[1], n[2], n[3], n[4], d["mega_ball"]])
    return path


def export_draws_jsonl(draws):
    path = os.path.join(OUT_DIR, "draws.jsonl")
    with open(path, "w") as f:
        for d in draws:
            obj = {
                "draw_date": d["draw_date"],
                "numbers": sorted(d["numbers"]),
                "mega_ball": d["mega_ball"]
            }
            f.write(json.dumps(obj) + "\n")
    return path


def compute_frequencies(draws):
    main = Counter()
    mega = Counter()
    for d in draws:
        for n in d["numbers"]:
            main[n] += 1
        mega[d["mega_ball"]] += 1
    return main, mega


def export_frequencies(main, mega):
    path = os.path.join(OUT_DIR, "frequencies.json")
    out = {
        "main_numbers": {str(k): v for k, v in sorted(main.items())},
        "mega_balls": {str(k): v for k, v in sorted(mega.items())}
    }
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    return path


def pattern_features(d):
    nums = sorted(d["numbers"]) 
    even_count = sum(1 for x in nums if x % 2 == 0)
    low_count = sum(1 for x in nums if x <= 35)
    consecutive_pairs = any(nums[i+1]-nums[i] == 1 for i in range(4))
    consecutive_triplet = any(nums[i+1]-nums[i] == 1 and nums[i+2]-nums[i+1] == 1 for i in range(3))
    total = sum(nums)
    nrange = nums[-1] - nums[0]
    return {
        "even_count": even_count,
        "low_count": low_count,
        "has_consecutive_pair": consecutive_pairs,
        "has_consecutive_triplet": consecutive_triplet,
        "sum": total,
        "range": nrange
    }


def export_patterns(draws):
    counts = defaultdict(int)
    features_rows_path = os.path.join(OUT_DIR, "draw_features.csv")
    with open(features_rows_path, "w", newline="") as fcsv:
        w = csv.writer(fcsv)
        w.writerow(["draw_date","even_count","low_count","has_consecutive_pair","has_consecutive_triplet","sum","range"]) 
        for d in draws:
            feats = pattern_features(d)
            w.writerow([d["draw_date"], feats["even_count"], feats["low_count"], int(feats["has_consecutive_pair"]), int(feats["has_consecutive_triplet"]), feats["sum"], feats["range"]])
            if feats["has_consecutive_pair"]:
                counts["consecutive_pairs"] += 1
            if feats["has_consecutive_triplet"]:
                counts["consecutive_triplets"] += 1
            if feats["even_count"] == 5:
                counts["all_even"] += 1
            if feats["even_count"] == 0:
                counts["all_odd"] += 1
            if feats["low_count"] >= 4:
                counts["mostly_low"] += 1
            if feats["low_count"] <= 1:
                counts["mostly_high"] += 1
            # sum buckets
            bucket = f"{(feats['sum']//50)*50}-{(feats['sum']//50)*50+49}"
            counts[f"sum_bucket::{bucket}"] += 1
    # aggregate json
    agg = {k: v for k, v in counts.items()}
    agg_path = os.path.join(OUT_DIR, "patterns_aggregate.json")
    with open(agg_path, "w") as f:
        json.dump(agg, f, indent=2)
    return features_rows_path, agg_path


def export_temporal(draws):
    # year/month/dow aggregations
    from datetime import date
    import calendar
    yearly = defaultdict(lambda: {"draw_count":0, "avg_main":0.0})
    monthly = defaultdict(lambda: {"draw_count":0, "avg_main":0.0, "avg_mega":0.0})
    dow = defaultdict(lambda: {"draw_count":0, "avg_main":0.0})

    # first pass: collect lists
    y_nums = defaultdict(list)
    m_nums = defaultdict(list)
    m_megas = defaultdict(list)
    d_nums = defaultdict(list)

    for d in draws:
        dt = datetime.strptime(d["draw_date"], "%Y-%m-%d").date()
        y = dt.year
        m = dt.month
        day = dt.strftime("%A")
        nums = d["numbers"]
        y_nums[y].extend(nums)
        m_nums[m].extend(nums)
        m_megas[m].append(d["mega_ball"])
        d_nums[day].extend(nums)

    for y, nums in y_nums.items():
        yearly[y]["draw_count"] = len([1 for d in draws if d["draw_date"].startswith(str(y))])
        yearly[y]["avg_main"] = round(mean(nums), 3) if nums else 0.0

    for m, nums in m_nums.items():
        monthly[m]["draw_count"] = len([1 for d in draws if int(d["draw_date"][5:7]) == m])
        monthly[m]["avg_main"] = round(mean(nums), 3) if nums else 0.0
        monthly[m]["avg_mega"] = round(mean(m_megas[m]), 3) if m_megas[m] else 0.0

    for day, nums in d_nums.items():
        dow[day]["draw_count"] = len([1 for d in draws if datetime.strptime(d["draw_date"], "%Y-%m-%d").strftime("%A") == day])
        dow[day]["avg_main"] = round(mean(nums), 3) if nums else 0.0

    # write json
    yearly_path = os.path.join(OUT_DIR, "temporal_yearly.json")
    with open(yearly_path, "w") as f:
        json.dump({str(k): v for k, v in sorted(yearly.items())}, f, indent=2)

    monthly_path = os.path.join(OUT_DIR, "temporal_monthly.json")
    with open(monthly_path, "w") as f:
        json.dump({str(k): v for k, v in sorted(monthly.items())}, f, indent=2)

    dow_path = os.path.join(OUT_DIR, "temporal_dow.json")
    # order days Mon..Sun for readability
    order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    ordered = {k: dow[k] for k in order if k in dow}
    with open(dow_path, "w") as f:
        json.dump(ordered, f, indent=2)

    return yearly_path, monthly_path, dow_path


def export_anomalies(main_freq, mega_freq, draws):
    total_main = sum(main_freq.values())
    total_mega = sum(mega_freq.values())
    expected_main = total_main / 70.0
    expected_mega = total_mega / 25.0

    def deviation_list(freq, expected):
        items = []
        for n in range(1, 71 if expected==expected_main else 26):
            c = freq.get(n, 0)
            dev = 0 if expected == 0 else (c - expected) / expected
            items.append({"number": n, "count": c, "deviation_pct": round(dev*100, 2)})
        return items

    anomalies = {
        "main": {
            "expected": expected_main,
            "by_number": deviation_list(main_freq, expected_main)
        },
        "mega": {
            "expected": expected_mega,
            "by_number": deviation_list(mega_freq, expected_mega)
        }
    }

    # sort for convenience
    anomalies["main"]["by_number"].sort(key=lambda x: x["deviation_pct"], reverse=True)
    anomalies["mega"]["by_number"].sort(key=lambda x: x["deviation_pct"], reverse=True)

    path = os.path.join(OUT_DIR, "anomalies.json")
    with open(path, "w") as f:
        json.dump(anomalies, f, indent=2)
    return path


def export_predictions(predictions):
    path = os.path.join(OUT_DIR, "predictions.json")
    with open(path, "w") as f:
        json.dump(predictions, f, indent=2)
    return path


def write_readme(summary):
    path = os.path.join(OUT_DIR, "README.md")
    with open(path, "w") as f:
        f.write("# Lottery AI Export\n\n")
        f.write("This folder contains normalized, AI-friendly datasets (CSV/JSON/JSONL) for GPT-style analysis.\n\n")
        f.write("## Files\n")
        f.write("- draws.csv: one row per draw with 5 main numbers + mega ball.\n")
        f.write("- draws.jsonl: one JSON object per line for streaming/RAG pipelines.\n")
        f.write("- frequencies.json: overall frequency counts for main numbers and mega balls.\n")
        f.write("- draw_features.csv: engineered features per draw (even_count, low_count, sums, ranges, consecutive flags).\n")
        f.write("- patterns_aggregate.json: aggregate counts for key patterns and sum buckets.\n")
        f.write("- temporal_yearly.json / temporal_monthly.json / temporal_dow.json: temporal aggregates.\n")
        f.write("- anomalies.json: expected-vs-actual deviations for each number.\n")
        f.write("- predictions.json: generated prediction sets.\n\n")
        f.write("## Schema\n")
        f.write("draws.csv columns: draw_date (YYYY-MM-DD), n1..n5 (sorted), mega_ball.\n")
        f.write("draw_features.csv columns: draw_date, even_count, low_count, has_consecutive_pair (0/1), has_consecutive_triplet (0/1), sum, range.\n\n")
        f.write("## Notes for GPT\n")
        f.write("- Prefer draws.jsonl for chunked ingestion.\n")
        f.write("- Use frequencies.json and anomalies.json for quick outlier scanning.\n")
        f.write("- Combine temporal_* files to reason about regime changes (e.g., 2014 format shift).\n\n")
        f.write("## Summary\n")
        f.write(json.dumps(summary, indent=2))
    return path


def main():
    draws = load_data()

    # basic summary
    summary = {
        "draw_count": len(draws),
        "date_range": {
            "start": min(d["draw_date"] for d in draws),
            "end": max(d["draw_date"] for d in draws)
        }
    }

    csv_path = export_draws_csv(draws)
    jsonl_path = export_draws_jsonl(draws)

    main_freq, mega_freq = compute_frequencies(draws)
    freq_path = export_frequencies(main_freq, mega_freq)

    features_path, patterns_path = export_patterns(draws)
    yearly_path, monthly_path, dow_path = export_temporal(draws)
    anomalies_path = export_anomalies(main_freq, mega_freq, draws)

    # optional: reuse the simple predictions from analysis (recompute lightweight)
    hot_main = [n for n, _ in Counter([x for d in draws for x in d["numbers"]]).most_common(10)]
    cold_main = [n for n, _ in Counter([x for d in draws for x in d["numbers"]]).most_common()[-10:]]
    hot_mega = [n for n, _ in Counter([d["mega_ball"] for d in draws]).most_common(5)]
    import random
    random.seed(42)
    random_main = sorted(random.sample(range(1,71), 5))
    random_mega = random.randint(1,25)
    predictions = {
        "hot_numbers": {"main": sorted(hot_main[:5]), "mega": hot_mega[0]},
        "cold_numbers": {"main": sorted(cold_main[:5]), "mega": hot_mega[-1]},
        "balanced": {"main": sorted(hot_main[:3] + cold_main[:2]), "mega": hot_mega[1]},
        "random": {"main": random_main, "mega": random_mega}
    }
    predictions_path = export_predictions(predictions)

    readme_path = write_readme(summary)

    print("Export complete:")
    for p in [csv_path, jsonl_path, freq_path, features_path, patterns_path, yearly_path, monthly_path, dow_path, anomalies_path, predictions_path, readme_path]:
        print("  ", p)

if __name__ == "__main__":
    main()

