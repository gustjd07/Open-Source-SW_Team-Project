import unittest

import pandas as pd

from src.traffic_analyzer import analyze_traffic_data, summarize_traffic


class TrafficAnalyzerTests(unittest.TestCase):
    def setUp(self):
        self.raw = pd.DataFrame(
            {
                "timestamp": ["2026-12-01 08:00", "2026-12-01 09:00", "2026-12-01 10:00"],
                "road_name": ["중앙대로", "중앙대로", "시청로"],
                "vehicle_count": [40, 90, 120],
                "avg_speed_kmh": [55, 32, 18],
                "capacity_per_hour": [100, 100, 100],
            }
        )

    def test_vc_ratio_and_levels(self):
        result = analyze_traffic_data(self.raw)
        self.assertEqual(result["congestion_level"].tolist(), ["원활", "혼잡", "매우 혼잡"])
        self.assertAlmostEqual(result.loc[1, "vc_ratio"], 0.9)

    def test_summary(self):
        result = analyze_traffic_data(self.raw)
        summary = summarize_traffic(result)
        self.assertEqual(summary["total_vehicles"], 250)
        self.assertEqual(summary["congested_observations"], 2)
        self.assertEqual(summary["most_congested_road"], "시청로")

    def test_korean_column_names_are_supported(self):
        korean = self.raw.rename(
            columns={
                "timestamp": "일시",
                "road_name": "도로명",
                "vehicle_count": "교통량",
                "avg_speed_kmh": "평균속도",
                "capacity_per_hour": "도로용량",
            }
        )
        result = analyze_traffic_data(korean)
        self.assertEqual(len(result), 3)
        self.assertAlmostEqual(result.loc[0, "vc_ratio"], 0.4)

    def test_invalid_rows_are_removed(self):
        raw = pd.concat(
            [self.raw, pd.DataFrame([{"timestamp": "bad", "road_name": "누락", "vehicle_count": 5,
                                      "avg_speed_kmh": 10, "capacity_per_hour": 50}])],
            ignore_index=True,
        )
        result = analyze_traffic_data(raw)
        self.assertEqual(len(result), 3)


if __name__ == "__main__":
    unittest.main()
