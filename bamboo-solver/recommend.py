from typing import Dict, List, Tuple

PRODUCT_STANDARDS = {
    'fan': {
        'name': '竹扇',
        'description': '精细图案编织，要求竹条韧性极佳、壁厚均匀',
        'icon': '🪭',
        'grade_range': ['S', 'A'],
        'ideal_mean_um': 2800,
        'tolerance_mean_um': 400,
        'max_std_um': 40,
        'max_maxdev_um': 80,
        'max_fluct': 15,
    },
    'mat': {
        'name': '凉席',
        'description': '平面编织，需要韧性优良、厚度适中',
        'icon': '🛏️',
        'grade_range': ['S', 'A', 'B'],
        'ideal_mean_um': 3500,
        'tolerance_mean_um': 800,
        'max_std_um': 80,
        'max_maxdev_um': 160,
        'max_fluct': 30,
    },
    'basket': {
        'name': '竹箩筐',
        'description': '承重编织，需要韧性良好、壁厚扎实',
        'icon': '🧺',
        'grade_range': ['S', 'A', 'B', 'C'],
        'ideal_mean_um': 4200,
        'tolerance_mean_um': 1000,
        'max_std_um': 120,
        'max_maxdev_um': 240,
        'max_fluct': 45,
    },
}

GRADE_SCORE = {'S': 100, 'A': 85, 'B': 70, 'C': 55, 'D': 30}


def calc_product_score(
    product_key: str,
    stats: Dict[str, float],
    grade: str,
) -> Tuple[float, List[str]]:
    standard = PRODUCT_STANDARDS[product_key]
    reasons = []
    score = 0.0

    if grade in standard['grade_range']:
        grade_score = GRADE_SCORE.get(grade, 0)
        score += 0.35 * grade_score
        reasons.append(f'韧性等级{grade}符合要求')
    else:
        reasons.append(f'韧性等级{grade}偏低')

    mean = stats['mean']
    ideal = standard['ideal_mean_um']
    tol = standard['tolerance_mean_um']
    mean_diff = abs(mean - ideal)
    if mean_diff <= tol * 0.3:
        score += 0.30 * 100
        reasons.append(f'平均厚度{mean:.0f}μm适中')
    elif mean_diff <= tol:
        score += 0.30 * (100 - (mean_diff / tol) * 50)
        reasons.append(f'平均厚度{mean:.0f}μm尚可')
    else:
        reasons.append(f'平均厚度{mean:.0f}μm偏差较大')

    std = stats['std']
    if std <= standard['max_std_um'] * 0.5:
        score += 0.20 * 100
        reasons.append('壁厚非常均匀')
    elif std <= standard['max_std_um']:
        score += 0.20 * (100 - (std / standard['max_std_um']) * 50)
        reasons.append('壁厚均匀度尚可')
    else:
        reasons.append('壁厚均匀度偏差较大')

    max_dev = stats['max_deviation']
    if max_dev <= standard['max_maxdev_um'] * 0.5:
        score += 0.15 * 100
    elif max_dev <= standard['max_maxdev_um']:
        score += 0.15 * (100 - (max_dev / standard['max_maxdev_um']) * 50)

    fluct = stats['fluctuation_count']
    if fluct <= standard['max_fluct'] * 0.5:
        score += 0.0 * 100
    elif fluct <= standard['max_fluct']:
        score += 0.0 * (100 - (fluct / standard['max_fluct']) * 50)

    return min(100.0, score), reasons


def recommend_product(
    stats: Dict[str, float],
    grade: str,
) -> Dict:
    scores = {}
    for key in PRODUCT_STANDARDS:
        score, reasons = calc_product_score(key, stats, grade)
        scores[key] = {'score': score, 'reasons': reasons}

    best_key = max(scores, key=lambda k: scores[k]['score'])
    best = scores[best_key]
    standard = PRODUCT_STANDARDS[best_key]

    return {
        'recommended': best_key,
        'product_name': standard['name'],
        'icon': standard['icon'],
        'description': standard['description'],
        'match_score': round(best['score'], 1),
        'reasons': best['reasons'],
        'all_scores': {
            k: {
                'name': PRODUCT_STANDARDS[k]['name'],
                'icon': PRODUCT_STANDARDS[k]['icon'],
                'score': round(v['score'], 1),
            }
            for k, v in scores.items()
        },
    }
