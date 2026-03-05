import tkinter as tk
from tkinter import ttk
import logging
from src.ui.gui.population_frame import PopulationInputFrame
from src.core.questionnaire_processor import QuestionnaireProcessor

logger = logging.getLogger(__name__)

class MainWindow:
    """主窗口"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("EasyPsych - 心理学问卷模拟系统")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        self.processor = QuestionnaireProcessor()
        self._create_widgets()

    def _create_widgets(self):
        """创建界面组件"""
        # 标题
        title_label = ttk.Label(
            self.root,
            text="EasyPsych - 心理学问卷模拟系统",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=10)

        # 创建Notebook
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # 人群描述标签页
        population_frame = ttk.Frame(notebook)
        notebook.add(population_frame, text="人群描述")

        self.population_input = PopulationInputFrame(
            population_frame,
            on_generate_callback=self._on_generate
        )
        self.population_input.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 设置标签页
        settings_frame = ttk.Frame(notebook)
        notebook.add(settings_frame, text="设置")

        self._create_settings_tab(settings_frame)

        # 按钮框架
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=10)

        self.generate_btn = ttk.Button(
            button_frame,
            text="开始生成",
            command=self._on_generate
        )
        self.generate_btn.pack(side=tk.LEFT, padx=5)

        self.cancel_btn = ttk.Button(
            button_frame,
            text="取消",
            command=self._on_cancel
        )
        self.cancel_btn.pack(side=tk.LEFT, padx=5)

    def _create_settings_tab(self, parent):
        """创建设置标签页"""
        # API设置
        api_frame = ttk.LabelFrame(parent, text="API设置")
        api_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(api_frame, text="API密钥:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.api_key_entry = ttk.Entry(api_frame, width=50)
        self.api_key_entry.grid(row=0, column=1, padx=5, pady=5)

        # 输出设置
        output_frame = ttk.LabelFrame(parent, text="输出设置")
        output_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(output_frame, text="输出格式:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.output_format = ttk.Combobox(output_frame, values=["Excel", "CSV"])
        self.output_format.set("Excel")
        self.output_format.grid(row=0, column=1, padx=5, pady=5)

    def _on_generate(self):
        """生成按钮点击事件"""
        # 验证输入
        is_valid, error = self.population_input.validate()
        if not is_valid:
            tk.messagebox.showerror("错误", error)
            return

        # 获取描述
        params, error = self.population_input.parse_description()
        if error:
            tk.messagebox.showerror("错误", error)
            return

        # 开始处理
        self.generate_btn.config(state=tk.DISABLED)

        def progress_callback(progress, message):
            logger.info(f"进度: {progress}% - {message}")

        try:
            result = self.processor.process_questionnaire(
                questionnaire_path="",
                population_description="",
                output_path="",
                progress_callback=progress_callback
            )

            if result['success']:
                tk.messagebox.showinfo("成功", "处理完成！")
            else:
                tk.messagebox.showerror("错误", result['error'])

        except Exception as e:
            tk.messagebox.showerror("错误", str(e))

        finally:
            self.generate_btn.config(state=tk.NORMAL)

    def _on_cancel(self):
        """取消按钮点击事件"""
        if tk.messagebox.askyesno("确认", "确定要取消吗？"):
            self.root.destroy()

    def run(self):
        """运行主窗口"""
        self.root.mainloop()

    @staticmethod
    def run():
        """静态方法运行主窗口"""
        app = MainWindow()
        app.run()