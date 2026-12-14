"""Analisador de telemetria de sensores industriais.

Lê um CSV (timestamp,sensor_id,temperature_c,vibration_mm_s,pressure_kpa),
calcula estatísticas por grandeza e sinaliza anomalias por z-score e por
limites físicos configuráveis.
"""
from __future__ import annotations
import argparse, csv, json, math, statistics, sys
from dataclasses import dataclass, asdict
from pathlib import Path

FIELDS = ("temperature_c", "vibration_mm_s", "pressure_kpa")
# Limites físicos plausíveis para um motor/equipamento industrial genérico.
LIMITS = {"temperature_c": (-20.0, 120.0), "vibration_mm_s": (0.0, 12.0),
          "pressure_kpa": (50.0, 400.0)}

@dataclass
class Reading:
    timestamp: str
    sensor_id: str
    temperature_c: float
    vibration_mm_s: float
    pressure_kpa: float

@dataclass
class Anomaly:
    timestamp: str
    sensor_id: str
    field: str
    value: float
    reason: str

def parse_csv(path: str | Path) -> list[Reading]:
    readings: list[Reading] = []
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        required = {"timestamp", "sensor_id", *FIELDS}
        if reader.fieldnames is None or not required.issubset(reader.fieldnames):
            raise ValueError(f"CSV deve conter as colunas: {sorted(required)}")
        for line, row in enumerate(reader, start=2):
            try:
                readings.append(Reading(row["timestamp"], row["sensor_id"],
                    *(float(row[f]) for f in FIELDS)))
            except (TypeError, ValueError) as exc:
                raise ValueError(f"Linha {line} inválida: {row}") from exc
    if not readings:
        raise ValueError("CSV sem leituras.")
    return readings

def summarize(readings: list[Reading]) -> dict[str, dict[str, float]]:
    summary = {}
    for field in FIELDS:
        values = [getattr(r, field) for r in readings]
        summary[field] = {
            "count": len(values), "mean": statistics.fmean(values),
            "min": min(values), "max": max(values),
            "stdev": statistics.pstdev(values) if len(values) > 1 else 0.0,
        }
    return summary

def detect_anomalies(readings: list[Reading], z_threshold: float = 2.5) -> list[Anomaly]:
    summary = summarize(readings)
    anomalies: list[Anomaly] = []
    for r in readings:
        for field in FIELDS:
            value = getattr(r, field)
            low, high = LIMITS[field]
            if not low <= value <= high:
                anomalies.append(Anomaly(r.timestamp, r.sensor_id, field, value,
                                         f"fora do limite físico [{low}, {high}]"))
                continue
            stdev = summary[field]["stdev"]
            if stdev > 0:
                z = abs(value - summary[field]["mean"]) / stdev
                if z > z_threshold:
                    anomalies.append(Anomaly(r.timestamp, r.sensor_id, field, value,
                                             f"z-score {z:.2f} > {z_threshold}"))
    return anomalies

def build_report(readings: list[Reading], z_threshold: float = 2.5) -> dict:
    return {"readings": len(readings),
            "sensors": sorted({r.sensor_id for r in readings}),
            "summary": summarize(readings),
            "anomalies": [asdict(a) for a in detect_anomalies(readings, z_threshold)]}

def print_report(report: dict) -> None:
    print(f"Leituras: {report['readings']} | Sensores: {', '.join(report['sensors'])}")
    for field, s in report["summary"].items():
        print(f"{field:16} média={s['mean']:.2f} min={s['min']:.2f} "
              f"max={s['max']:.2f} desvio={s['stdev']:.2f}")
    print(f"\nAnomalias detectadas: {len(report['anomalies'])}")
    for a in report["anomalies"]:
        print(f"  {a['timestamp']} {a['sensor_id']} {a['field']}={a['value']} ({a['reason']})")

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analisador de telemetria de sensores")
    parser.add_argument("csv", help="arquivo CSV de telemetria")
    parser.add_argument("--z-threshold", type=float, default=2.5)
    parser.add_argument("--json", action="store_true", help="saída em JSON")
    args = parser.parse_args(argv)
    try:
        report = build_report(parse_csv(args.csv), args.z_threshold)
    except (OSError, ValueError) as exc:
        print(f"Erro: {exc}", file=sys.stderr); return 1
    print(json.dumps(report, indent=2, ensure_ascii=False)) if args.json else print_report(report)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
