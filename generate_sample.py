"""Gera data/sample_telemetry.csv de forma determinística (seed fixa)."""
import csv, math, random
from pathlib import Path

def main() -> None:
    rng = random.Random(42)
    out = Path(__file__).parent / "data" / "sample_telemetry.csv"
    out.parent.mkdir(exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["timestamp", "sensor_id", "temperature_c", "vibration_mm_s", "pressure_kpa"])
        for i in range(120):
            temp = 72 + 6 * math.sin(i / 18) + rng.gauss(0, 1.2)
            vib = 2.4 + 0.5 * math.sin(i / 11) + abs(rng.gauss(0, 0.25))
            pres = 210 + 18 * math.cos(i / 25) + rng.gauss(0, 4)
            if i in (37, 88):      # anomalias injetadas de propósito
                vib += 7.5
            if i == 64:
                temp += 55         # acima do limite físico
            writer.writerow([f"2026-01-01T08:{i // 60:02d}:{i % 60:02d}", "MOTOR-01",
                             f"{temp:.2f}", f"{vib:.2f}", f"{pres:.2f}"])
    print(f"Gerado: {out}")

if __name__ == "__main__":
    main()
