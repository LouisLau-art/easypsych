import pytest
from src.generator.subject_generator import SubjectGenerator

class TestSubjectGenerator:
    """被试数据生成器测试"""

    @pytest.fixture
    def generator(self):
        return SubjectGenerator()

    def test_generate_simple_subjects(self, generator):
        """测试简单被试生成"""
        params = {
            'count': 10,
            'occupations': ['公务员'],
            'age_range': (30, 45),
            'gender_ratio': 0.5
        }
        subjects = generator.generate(params)
        assert len(subjects) == 10
        assert all(s['职业'] == '公务员' for s in subjects)
        assert all(30 <= s['年龄'] <= 45 for s in subjects)

    def test_generate_mixed_occupations(self, generator):
        """测试混合职业生成"""
        params = {
            'count': 20,
            'occupations': ['教师', '企业员工'],
            'age_range': (25, 55)
        }
        subjects = generator.generate(params)
        assert len(subjects) == 20
        occupations = [s['职业'] for s in subjects]
        assert '教师' in occupations
        assert '企业员工' in occupations