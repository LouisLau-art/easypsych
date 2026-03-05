import random
import numpy as np
from typing import Dict, List, Any, Tuple

class SubjectGenerator:
    """被试数据生成器 - 根据人群特征生成模拟被试"""

    def __init__(self):
        self.cities = ['一线城市', '二线城市', '三线城市', '县城', '乡镇']
        self.educations = ['初中', '高中', '中专', '大专', '本科', '硕士', '博士']

        self.occupation_features = {
            '公务员': {
                'age_bias': (28, 55),
                'education_bias': ['大专', '本科', '硕士'],
                'gender_bias': 0.6,
                'cities': ['二线城市', '三线城市', '县城']
            },
            '教师': {
                'age_bias': (25, 60),
                'education_bias': ['本科', '硕士', '博士'],
                'gender_bias': 0.7,
                'cities': ['二线城市', '三线城市']
            },
            '企业员工': {
                'age_bias': (22, 50),
                'education_bias': ['高中', '中专', '大专', '本科'],
                'gender_bias': 0.5,
                'cities': ['一线城市', '二线城市', '三线城市']
            },
            '学生': {
                'age_bias': (18, 25),
                'education_bias': ['高中', '中专', '大专', '本科'],
                'gender_bias': 0.5,
                'cities': ['一线城市', '二线城市']
            },
            '医生': {
                'age_bias': (26, 60),
                'education_bias': ['本科', '硕士', '博士'],
                'gender_bias': 0.6,
                'cities': ['一线城市', '二线城市']
            },
            '护士': {
                'age_bias': (22, 55),
                'education_bias': ['中专', '大专', '本科'],
                'gender_bias': 0.9,
                'cities': ['一线城市', '二线城市', '三线城市']
            }
        }

    def generate(self, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        count = params.get('count', 100)
        occupations = params.get('occupations', ['学生'])
        age_range = params.get('age_range', (18, 75))
        gender_ratio = params.get('gender_ratio', 0.5)
        education = params.get('education', None)
        city = params.get('city', None)

        subjects = []
        occupation_counts = self._distribute_by_occupation(count, occupations)

        for occupation, occ_count in occupation_counts.items():
            occ_subjects = self._generate_occupation_subjects(
                occupation, occ_count, age_range, gender_ratio, education, city
            )
            subjects.extend(occ_subjects)

        random.shuffle(subjects)

        for i, subject in enumerate(subjects, 1):
            subject['被试ID'] = i

        return subjects

    def _distribute_by_occupation(self, total: int, occupations: List[str]) -> Dict[str, int]:
        if len(occupations) == 1:
            return {occupations[0]: total}

        base_count = total // len(occupations)
        remainder = total % len(occupations)
        distribution = {}
        for i, occupation in enumerate(occupations):
            count = base_count + (1 if i < remainder else 0)
            distribution[occupation] = count

        return distribution

    def _generate_occupation_subjects(self, occupation: str, count: int,
                                     age_range: Tuple[int, int],
                                     gender_ratio: Optional[float],
                                     education: Optional[str],
                                     city: Optional[str]) -> List[Dict[str, Any]]:
        subjects = []
        features = self.occupation_features.get(occupation, self.occupation_features['学生'])

        for _ in range(count):
            subject = {
                '职业': occupation,
                '年龄': random.randint(max(age_range[0], features['age_bias'][0]),
                                     min(age_range[1], features['age_bias'][1])),
                '性别': random.choice(['男', '女']),
                '教育程度': education or random.choice(features['education_bias']),
                '城市': city or random.choice(features['cities'])
            }

            if gender_ratio is not None:
                subject['性别'] = '男' if random.random() < gender_ratio else '女'

            subjects.append(subject)

        return subjects