import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from telemetry import Reading, parse_csv, summarize, detect_anomalies

def sample():
    return [Reading(f"t{i}", "S1", 70.0 + i, 2.0, 200.0) for i in range(5)]

class TestTelemetry(unittest.TestCase):
    def test_summary_mean_and_range(self):
        s = summarize(sample())["temperature_c"]
        self.assertEqual(s["count"], 5); self.assertAlmostEqual(s["mean"], 72.0)
        self.assertEqual((s["min"], s["max"]), (70.0, 74.0))

    def test_physical_limit_anomaly(self):
        readings = sample() + [Reading("tX", "S1", 200.0, 2.0, 200.0)]
        fields = [a.field for a in detect_anomalies(readings)]
        self.assertIn("temperature_c", fields)

    def test_no_anomaly_on_clean_data(self):
        self.assertEqual(detect_anomalies(sample()), [])

    def test_parse_csv_and_bad_header(self):
        with tempfile.TemporaryDirectory() as d:
            good = Path(d) / "ok.csv"
            good.write_text("timestamp,sensor_id,temperature_c,vibration_mm_s,pressure_kpa\n"
                            "t0,S1,70,2,200\n", encoding="utf-8")
            self.assertEqual(len(parse_csv(good)), 1)
            bad = Path(d) / "bad.csv"; bad.write_text("a,b\n1,2\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                parse_csv(bad)

if __name__ == "__main__":
    unittest.main()
