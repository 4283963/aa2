from typing import Dict, Tuple

GRADE_DESCRIPTIONS = {
    'S': '韧性极佳，壁厚均匀如精钢，适合编织精细图案',
    'A': '韧性优良，壁厚均匀，适合常规编织用途',
    'B': '韧性良好，壁厚略有波动，适合一般编织',
    'C': '韧性一般，壁厚波动较大，适合简单编织',
    'D': '韧性较差，壁厚不均，建议淘汰或特殊处理'
}

STD_THRESHOLD_UM = 100.0
FLUCT_THRESHOLD = 40.0
MAXDEV_THRESHOLD_UM = 200.0


def calc_grade(stats: Dict[str, float]) -> Tuple[str, str]:
    std = stats['std']
    fluctuation = stats['fluctuation_count']
    max_dev = stats['max_deviation']

    std_norm = min(1.0, std / STD_THRESHOLD_UM)
    fluct_norm = min(1.0, fluctuation / FLUCT_THRESHOLD)
    maxdev_norm = min(1.0, max_dev / MAXDEV_THRESHOLD_UM)

    score = 1.0 - (0.4 * std_norm + 0.3 * fluct_norm + 0.3 * maxdev_norm)

    if score >= 0.80:
        grade = 'S'
    elif score >= 0.65:
        grade = 'A'
    elif score >= 0.50:
        grade = 'B'
    elif score >= 0.30:
        grade = 'C'
    else:
        grade = 'D'
    return grade, GRADE_DESCRIPTIONS[grade]
