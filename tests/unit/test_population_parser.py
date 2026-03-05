import pytest
from src.parser.population_parser import PopulationParser

class TestPopulationParser:
    """人群描述解析器测试"""

    @pytest.fixture
    def parser(self):
        return PopulationParser()

    def test_parse_simple_description(self, parser):
        """测试简单描述解析"""
        description = "我需要100个公务员，年龄30-45岁，男女各半"
        result = parser.parse(description)
        assert result['count'] == 100
        assert '公务员' in result['occupations']
        assert result['age_range'] == (30, 45)

    def test_parse_complex_description(self, parser):
        """测试复杂描述解析"""
        description = "需要200个被试，包括100个教师和100个企业员工，年龄25-55岁"
        result = parser.parse(description)
        assert result['count'] == 200
        assert result['occupations'] == ['教师', '企业员工']
        assert result['age_range'] == (25, 55)

    def test_parse_with_education(self, parser):
        """测试包含教育程度的描述"""
        description = "需要50个本科毕业的公务员"
        result = parser.parse(description)
        assert result['count'] == 50
        assert result['education'] == '本科'