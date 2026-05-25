import json
import sys
import os
import subprocess
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from solver import solve, calc_statistics, calc_grade, moving_average_smooth, gaussian_smooth, remove_outliers, find_peaks


class TestPreprocess(unittest.TestCase):
    def test_moving_average_smooth(self):
        data = [1.0, 2.0, 3.0, 4.0, 5.0]
        result = moving_average_smooth(data, window=3)
        self.assertEqual(len(result), len(data))
        self.assertAlmostEqual(result[0], (1.0 + 2.0) / 2)
        self.assertAlmostEqual(result[2], (2.0 + 3.0 + 4.0) / 3)

    def test_gaussian_smooth(self):
        data = [100.0, 105.0, 102.0, 108.0, 101.0]
        result = gaussian_smooth(data, sigma=1.0)
        self.assertEqual(len(result), len(data))
        self.assertNotEqual(result, data)

    def test_remove_outliers(self):
        data = [100.0, 101.0, 99.0, 102.0, 101.0, 98.0, 100.0, 500.0]
        result = remove_outliers(data, threshold=2.0)
        self.assertEqual(len(result), len(data))
        self.assertLess(result[7], 200.0)

    def test_remove_outliers_no_outliers(self):
        data = [100.0, 101.0, 102.0, 103.0, 104.0]
        result = remove_outliers(data, threshold=3.0)
        self.assertEqual(result, data)


class TestStatistics(unittest.TestCase):
    def test_calc_statistics_empty(self):
        stats = calc_statistics([])
        self.assertEqual(stats['mean'], 0)
        self.assertEqual(stats['std'], 0)

    def test_calc_statistics_uniform(self):
        data = [100.0] * 50
        stats = calc_statistics(data)
        self.assertAlmostEqual(stats['mean'], 100.0)
        self.assertAlmostEqual(stats['std'], 0.0)
        self.assertEqual(stats['fluctuation_count'], 0)

    def test_calc_statistics_fluctuating(self):
        data = [100, 110, 100, 110, 100, 110, 100, 110, 100, 110]
        stats = calc_statistics(data)
        self.assertGreater(stats['std'], 0)
        self.assertGreater(stats['fluctuation_count'], 0)

    def test_find_peaks(self):
        data = [100, 110, 105, 120, 100, 115, 105]
        peaks = find_peaks(data, min_prominence=5.0)
        self.assertGreater(len(peaks), 0)
        for p in peaks:
            self.assertIn(p['type'], ['peak', 'valley'])
            self.assertIn('index', p)
            self.assertIn('value', p)


class TestGrade(unittest.TestCase):
    def test_grade_s(self):
        stats = {'mean': 100, 'std': 2, 'max_deviation': 5, 'min_deviation': 0, 'fluctuation_count': 2}
        grade, desc = calc_grade(stats)
        self.assertEqual(grade, 'S')

    def test_grade_d(self):
        stats = {'mean': 100, 'std': 90, 'max_deviation': 180, 'min_deviation': 0, 'fluctuation_count': 38}
        grade, desc = calc_grade(stats)
        self.assertEqual(grade, 'D')

    def test_grade_range(self):
        for std_val in range(0, 80, 10):
            stats = {'mean': 100, 'std': std_val, 'max_deviation': std_val * 2, 'min_deviation': 0, 'fluctuation_count': 5}
            grade, desc = calc_grade(stats)
            self.assertIn(grade, ['S', 'A', 'B', 'C', 'D'])


class TestSolver(unittest.TestCase):
    def test_solve_uniform(self):
        data = [100.0] * 100
        result = solve(data, 1.0)
        self.assertIn(result['grade'], ['S', 'A'])
        self.assertEqual(len(result['smoothed_curve']), len(data))
        self.assertIn('statistics', result)
        self.assertIn('peaks', result)

    def test_solve_fluctuating(self):
        data = [100 + i % 40 - 20 + (i % 3) * 5 for i in range(100)]
        result = solve(data, 1.0)
        self.assertIn(result['grade'], ['A', 'B', 'C', 'D'])
        self.assertGreater(len(result['smoothed_curve']), 0)
        self.assertGreater(result['statistics']['fluctuation_count'], 0)

    def test_solve_with_peaks(self):
        data = [100.0] * 150
        for i in range(30, 70):
            data[i] = 100.0 + 50.0 * (1.0 - abs(50 - i) / 20.0) ** 2
        for i in range(80, 120):
            data[i] = 100.0 - 40.0 * (1.0 - abs(100 - i) / 20.0) ** 2
        result = solve(data, 1.0)
        self.assertGreater(len(result['peaks']), 0)

    def test_solve_result_structure(self):
        data = [100.0] * 50
        result = solve(data, 1.0)
        required_keys = ['grade', 'grade_description', 'statistics', 'smoothed_curve', 'peaks']
        for key in required_keys:
            self.assertIn(key, result)
        stats_keys = ['mean', 'std', 'max_deviation', 'min_deviation', 'fluctuation_count']
        for key in stats_keys:
            self.assertIn(key, result['statistics'])


class TestStdinStdout(unittest.TestCase):
    def test_full_pipeline(self):
        test_data = [100.0 + i % 10 - 5 for i in range(50)]
        request = json.dumps({'thickness_data': test_data, 'sample_interval': 1.0})
        solver_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'solver.py')
        result = subprocess.run(
            [sys.executable, solver_path],
            input=request,
            capture_output=True,
            text=True,
            timeout=10
        )
        self.assertEqual(result.returncode, 0)
        output = json.loads(result.stdout.strip())
        self.assertIn(output['grade'], ['S', 'A', 'B', 'C', 'D'])
        self.assertEqual(len(output['smoothed_curve']), len(test_data))
        self.assertIn('statistics', output)

    def test_empty_data(self):
        request = json.dumps({'thickness_data': [], 'sample_interval': 1.0})
        solver_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'solver.py')
        result = subprocess.run(
            [sys.executable, solver_path],
            input=request,
            capture_output=True,
            text=True,
            timeout=10
        )
        self.assertEqual(result.returncode, 0)
        output = json.loads(result.stdout.strip())
        self.assertEqual(output['grade'], 'D')
        self.assertEqual(len(output['smoothed_curve']), 0)

    def test_invalid_json(self):
        solver_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'solver.py')
        result = subprocess.run(
            [sys.executable, solver_path],
            input='invalid json',
            capture_output=True,
            text=True,
            timeout=10
        )
        self.assertEqual(result.returncode, 0)
        output = json.loads(result.stdout.strip())
        self.assertEqual(output['grade'], 'D')


if __name__ == '__main__':
    unittest.main()
