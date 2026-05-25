import math
from typing import Dict, List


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


def find_peaks(data: List[float], min_prominence: float = 5.0) -> List[dict]:
    peaks = []
    n = len(data)
    if n < 3:
        return peaks
    i = 1
    while i < n - 1:
        if data[i] > data[i - 1] and data[i] > data[i + 1]:
            prominence = data[i] - min(data[i - 1], data[i + 1])
            if prominence >= min_prominence:
                peaks.append({'index': i, 'value': data[i], 'type': 'peak'})
        elif data[i] < data[i - 1] and data[i] < data[i + 1]:
            prominence = max(data[i - 1], data[i + 1]) - data[i]
            if prominence >= min_prominence:
                peaks.append({'index': i, 'value': data[i], 'type': 'valley'})
        i += 1
    return peaks
