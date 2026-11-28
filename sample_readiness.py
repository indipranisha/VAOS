"""Collection readiness for confirmed camera crops, independent of model quality."""
def reviewed_sample_readiness(counts):
    counts = [int(n) for n in counts.values() if int(n) > 0]
    total = sum(counts)
    balance = min(counts) / max(counts) if len(counts) > 1 else None
    volume = min(1, total / 500)
    score = round(100 * volume if balance is None else 80 * volume + 20 * min(1, balance / .25))
    return {"score": score, "level": "Foundation" if total < 20 else "Developing" if total < 100 else "Samples collected",
            "reviewed_samples": total, "class_count": len(counts), "class_balance": balance,
            "scope": "confirmed_camera_samples", "formula_version": 2}
