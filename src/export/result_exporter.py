import pandas as pd
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

class ResultExporter:
    """结果导出器"""

    def __init__(self):
        self.supported_formats = ['xlsx', 'csv']

    def export(self, results: List[Dict[str, Any]],
               questions: List[Dict[str, Any]],
               output_path: str,
               format: str = 'xlsx') -> str:
        if format not in self.supported_formats:
            raise ValueError(f"不支持的格式: {format}")

        df = self._build_dataframe(results, questions)

        if format == 'xlsx':
            return self._export_excel(df, output_path)
        elif format == 'csv':
            return self._export_csv(df, output_path)

    def _build_dataframe(self, results: List[Dict[str, Any]],
                        questions: List[Dict[str, Any]]) -> pd.DataFrame:
        data = []

        for result in results:
            subject = result['subject']
            answers = result['answers']

            row = {
                '被试ID': subject.get('被试ID'),
                '性别': subject.get('性别'),
                '年龄': subject.get('年龄'),
                '职业': subject.get('职业'),
                '教育程度': subject.get('教育程度'),
                '城市': subject.get('城市')
            }

            answer_content = answers.get('content', '')
            parsed_answers = self._parse_answers(answer_content, len(questions))

            for i, answer in enumerate(parsed_answers, 1):
                row[f'问题{i}'] = answer

            row['使用模型'] = answers.get('model_used')
            row['Token用量'] = answers.get('tokens_used')

            data.append(row)

        return pd.DataFrame(data)

    def _parse_answers(self, content: str, question_count: int) -> List[str]:
        lines = [line.strip() for line in content.split('\n') if line.strip()]

        answers = []
        for line in lines:
            if line and len(line) < 200:
                answers.append(line)

        while len(answers) < question_count:
            answers.append('')
        return answers[:question_count]

    def _export_excel(self, df: pd.DataFrame, output_path: str) -> str:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"EasyPsych_Results_{timestamp}.xlsx"

        if not output_path.endswith('.xlsx'):
            output_path = Path(output_path) / filename

        df.to_excel(output_path, index=False)
        return str(output_path)

    def _export_csv(self, df: pd.DataFrame, output_path: str) -> str:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"EasyPsych_Results_{timestamp}.csv"

        if not output_path.endswith('.csv'):
            output_path = Path(output_path) / filename

        df.to_csv(output_path, index=False, encoding='utf-8-sig')
        return str(output_path)