import re
from typing import Dict, List, Any, Optional, Tuple

class PopulationParser:
    """人群描述解析器 - 理解自然语言描述的人群特征"""

    def __init__(self):
        self.occupation_keywords = [
            '公务员', '教师', '企业员工', '学生', '医生', '护士',
            '警察', '律师', '工程师', '会计', '销售', '自由职业'
        ]
        self.education_keywords = [
            '初中', '高中', '中专', '大专', '本科', '硕士', '博士'
        ]

    def parse(self, description: str) -> Dict[str, Any]:
        """解析人群描述"""
        result = {
            'count': 100,
            'occupations': [],
            'age_range': (18, 75),
            'gender_ratio': None,
            'education': None,
            'city': None,
            'custom_features': {}
        }

        result['count'] = self._extract_count(description)
        result['occupations'] = self._extract_occupations(description)
        result['age_range'] = self._extract_age_range(description)
        result['gender_ratio'] = self._extract_gender_ratio(description)
        result['education'] = self._extract_education(description)
        result['city'] = self._extract_city(description)

        return result

    def _extract_count(self, text: str) -> int:
        patterns = [r'(\d+)\s*个', r'(\d+)\s*人', r'需要\s*(\d+)', r'(\d+)\s*名']
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return int(match.group(1))
        return 100

    def _extract_occupations(self, text: str) -> List[str]:
        occupations = []
        for keyword in self.occupation_keywords:
            if keyword in text:
                occupations.append(keyword)
        return occupations if occupations else ['学生']

    def _extract_age_range(self, text: str) -> Tuple[int, int]:
        patterns = [
            r'年龄\s*(\d+)-(\d+)',
            r'(\d+)\s*[-~到至]\s*(\d+)\s*岁',
            r'(\d+)\s*岁\s*[-~到至]\s*(\d+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return (int(match.group(1)), int(match.group(2)))
        return (18, 75)

    def _extract_gender_ratio(self, text: str) -> Optional[float]:
        if '男女各半' in text or '男女比例1:1' in text:
            return 0.5
        elif '男性为主' in text or '男多' in text:
            return 0.7
        elif '女性为主' in text or '女多' in text:
            return 0.3
        elif '全男' in text or '全部男性' in text:
            return 1.0
        elif '全女' in text or '全部女性' in text:
            return 0.0
        return None

    def _extract_education(self, text: str) -> Optional[str]:
        for keyword in self.education_keywords:
            if keyword in text:
                return keyword
        return None

    def _extract_city(self, text: str) -> Optional[str]:
        city_patterns = [
            r'([一二三四线]线城市)',
            r'(北京|上海|广州|深圳|武汉|成都|西安)'
        ]
        for pattern in city_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return None

    def validate(self, description: str) -> Tuple[bool, Optional[str]]:
        if not description or not description.strip():
            return False, "描述不能为空"
        if len(description) < 10:
            return False, "描述过于简短，请提供更多细节"
        return True, None