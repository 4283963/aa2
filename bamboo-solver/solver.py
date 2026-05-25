import json
import sys
import math
from typing import Dict, Any, List

from grade import GRADE_DESCRIPTIONS, calc_grade
from recommend import recommend_product


def _empty_recommendation() -> Dict[str, Any]:
    return {
        'recommended': '',
        'product_name': '',
        'icon': '',
        'description': '',
        'match_score': 0,
        'reasons': [],
        'all_scores': {},
    }


def moving_average_smooth(data: List[float], window: int = 5) -> List[float]:
    if window <= 1 or len(data) < window:
        return data[:]
    smoothed = []
    half = window // 2
    for i in range(len(data)):
        start = max(0, i - half)
        end = min(len(data), i + half + 1)
        smoothed.append(sum(data[start:end]) / (end - start))
    return smoothed


def gaussian_smooth(data: List[float], sigma: float = 2.0) -> List[float]:
    n = len(data)
    if n < 3:
        return data[:]
    radius = int(3 * sigma)
    smoothed = []
    for i in range(n):
        weight_sum = 0.0
        value_sum = 0.0
        for j in range(max(0, i - radius), min(n, i + radius + 1)):
            dist = i - j
            weight = math.exp(-0.5 * (dist / sigma) ** 2)
            weight_sum += weight
            value_sum += data[j] * weight
        smoothed.append(value_sum / weight_sum if weight_sum > 0 else data[i])
    return smoothed


def remove_outliers(data: List[float], threshold: float = 3.0) -> List[float]:
    if len(data) < 3:
        return data[:]
    mean = sum(data) / len(data)
    std = math.sqrt(sum((x - mean) ** 2 for x in data) / len(data))
    if std == 0:
        return data[:]
    cleaned = []
    for x in data:
        if abs(x - mean) <= threshold * std:
            cleaned.append(x)
        else:
            cleaned.append(mean)
    return cleaned


def find_peaks(data: List[float], min_prominence: float = 5.0, window: int = 3) -> List[Dict[str, Any]]:
    peaks = []
    n = len(data)
    if n < 2 * window + 1:
        return peaks
    i = window
    while i < n - window:
        is_peak = True
        is_valley = True
        for w in range(1, window + 1):
            if data[i] <= data[i - w] or data[i] <= data[i + w]:
                is_peak = False
            if data[i] >= data[i - w] or data[i] >= data[i + w]:
                is_valley = False
            if not is_peak and not is_valley:
                break
        if is_peak:
            local_min = min(min(data[i - window:i]), min(data[i + 1:i + window + 1]))
            prominence = data[i] - local_min
            if prominence >= min_prominence:
                peaks.append({'index': i, 'value': data[i], 'type': 'peak'})
        elif is_valley:
            local_max = max(max(data[i - window:i]), max(data[i + 1:i + window + 1]))
            prominence = local_max - data[i]
            if prominence >= min_prominence:
                peaks.append({'index': i, 'value': data[i], 'type': 'valley'})
        i += 1
    return peaks


def calc_statistics(thickness_data: List[float]) -> Dict[str, float]:
    n = len(thickness_data)
    if n == 0:
        return {'mean': 0, 'std': 0, 'max_deviation': 0, 'min_deviation': 0, 'fluctuation_count': 0}
    mean = sum(thickness_data) / n
    variance = sum((x - mean) ** 2 for x in thickness_data) / n
    std = math.sqrt(variance)
    deviations = [abs(x - mean) for x in thickness_data]
    max_dev = max(deviations) if deviations else 0
    min_dev = min(deviations) if deviations else 0
    direction_changes = 0
    if n >= 3:
        prev_diff = thickness_data[1] - thickness_data[0]
        for i in range(2, n):
            curr_diff = thickness_data[i] - thickness_data[i - 1]
            if prev_diff * curr_diff < 0:
                direction_changes += 1
            prev_diff = curr_diff
    return {
        'mean': round(mean, 2),
        'std': round(std, 2),
        'max_deviation': round(max_dev, 2),
        'min_deviation': round(min_dev, 2),
        'fluctuation_count': direction_changes
    }


def solve(thickness_data: List[float], sample_interval: float) -> Dict[str, Any]:
    cleaned = remove_outliers(thickness_data, threshold=3.0)
    smoothed = gaussian_smooth(cleaned, sigma=2.0)
    smoothed = moving_average_smooth(smoothed, window=5)
    stats = calc_statistics(thickness_data)
    grade, description = calc_grade(stats)
    peaks = find_peaks(smoothed, min_prominence=2.0)
    recommendation = recommend_product(stats, grade)
    return {
        'grade': grade,
        'grade_description': description,
        'statistics': stats,
        'smoothed_curve': [round(v, 2) for v in smoothed],
        'peaks': peaks,
        'recommendation': recommendation,
    }


def main():
    try:
        raw_input = sys.stdin.read()
        request = json.loads(raw_input)
        thickness_data = request.get('thickness_data', [])
        sample_interval = request.get('sample_interval', 1.0)
        if not thickness_data:
            result = {
                'grade': 'D',
                'grade_description': '无有效数据',
                'statistics': {'mean': 0, 'std': 0, 'max_deviation': 0, 'min_deviation': 0, 'fluctuation_count': 0},
                'smoothed_curve': [],
                'peaks': [],
                'recommendation': _empty_recommendation(),
            }
        else:
            result = solve(thickness_data, sample_interval)
        print(json.dumps(result, ensure_ascii=False))
        sys.stdout.flush()
    except json.JSONDecodeError as e:
        error_result = {
            'grade': 'D',
            'grade_description': f'数据解析错误: {str(e)}',
            'statistics': {'mean': 0, 'std': 0, 'max_deviation': 0, 'min_deviation': 0, 'fluctuation_count': 0},
            'smoothed_curve': [],
            'peaks': [],
            'recommendation': _empty_recommendation(),
        }
        print(json.dumps(error_result, ensure_ascii=False))
        sys.stdout.flush()
    except Exception as e:
        error_result = {
            'grade': 'D',
            'grade_description': f'计算错误: {str(e)}',
            'statistics': {'mean': 0, 'std': 0, 'max_deviation': 0, 'min_deviation': 0, 'fluctuation_count': 0},
            'smoothed_curve': [],
            'peaks': [],
            'recommendation': _empty_recommendation(),
        }
        print(json.dumps(error_result, ensure_ascii=False))
        sys.stderr.write(f'Error: {str(e)}\n')
        sys.stderr.flush()


if __name__ == '__main__':
    main()
