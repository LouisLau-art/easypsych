import tkinter as tk
from tkinter import ttk, scrolledtext
from src.parser.population_parser import PopulationParser
from src.generator.subject_generator import SubjectGenerator

class PopulationInputFrame(ttk.LabelFrame):
    """人群描述输入框架"""

    def __init__(self, parent, on_generate_callback=None):
        super().__init__(parent, text="人群描述设置")
        self.parent = parent
        self.on_generate_callback = on_generate_callback
        self.parser = PopulationParser()
        self.generator = SubjectGenerator()

        self._create_widgets()

    def _create_widgets(self):
        # 描述输入框
        label = ttk.Label(self, text="请用自然语言描述您需要的人群：")
        label.pack(anchor=tk.W, padx=5, pady=5)

        self.description_text = scrolledtext.ScrolledText(
            self, height=8, wrap=tk.WORD
        )
        self.description_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 示例提示
        example_label = ttk.Label(
            self,
            text="示例：我需要100个公务员，年龄30-45岁，男女各半",
            foreground="gray"
        )
        example_label.pack(anchor=tk.W, padx=5, pady=2)

        # 模板按钮
        button_frame = ttk.Frame(self)
        button_frame.pack(fill=tk.X, padx=5, pady=5)

        self.civil_servant_btn = ttk.Button(
            button_frame, text="公务员模板",
            command=self._apply_civil_servant_template
        )
        self.civil_servant_btn.pack(side=tk.LEFT, padx=2)

        self.teacher_btn = ttk.Button(
            button_frame, text="教师模板",
            command=self._apply_teacher_template
        )
        self.teacher_btn.pack(side=tk.LEFT, padx=2)

        self.employee_btn = ttk.Button(
            button_frame, text="企业员工模板",
            command=self._apply_employee_template
        )
        self.employee_btn.pack(side=tk.LEFT, padx=2)

        self.student_btn = ttk.Button(
            button_frame, text="大学生模板",
            command=self._apply_student_template
        )
        self.student_btn.pack(side=tk.LEFT, padx=2)

        # 预览按钮
        preview_btn = ttk.Button(
            self, text="预览被试特征", command=self._preview_subjects
        )
        preview_btn.pack(anchor=tk.W, padx=5, pady=5)

    def _apply_civil_servant_template(self):
        template = """我需要100个公务员，具体要求：
- 年龄范围：30-45岁
- 性别比例：男女各半
- 教育程度：本科及以上
- 工作年限：3-15年
- 职务级别：科级及以下"""
        self.description_text.delete(1.0, tk.END)
        self.description_text.insert(tk.END, template)

    def _get_description(self):
        return self.description_text.get(1.0, tk.END).strip()

    def validate(self):
        description = self._get_description()
        if not description:
            return False, "请输入人群描述"
        if len(description) < 10:
            return False, "描述过于简短，请提供更多细节"
        return True, None

    def parse_description(self):
        description = self._get_description()
        is_valid, error = self.validate()
        if not is_valid:
            return None, error
        return self.parser.parse(description), None