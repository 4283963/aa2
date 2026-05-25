import math
from typing import List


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


def preprocess(data: List[float]) -> List[float]:
    cleaned = remove_outliers(data, threshold=3.0)
    smoothed = gaussian_smooth(cleaned, sigma=2.0)
    smoothed = moving_average_smooth(smoothed, window=5)
    return smoothed
