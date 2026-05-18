"""
GUI 主程序：tkinter 界面，包含全国分析、省份分析两个模块。
"""
import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from data_utils import load_data, get_province_data, filter_by_labels, filter_by_city_type
from visualization import (
    plot_elite_provinces,
    plot_province_elite_pie,
    plot_top100_provinces,
    plot_bubble_all,
    plot_province_scores,
    plot_province_elite,
    plot_province_top100_compare,      # 保留导入，即使不用也不影响
    plot_national_type_pie,            # 新增
    plot_province_type_pie,            # 新增
)

# 配色方案
COLORS = {
    "bg": "#f5f6fa",
    "left_bg": "#2c3e50",
    "left_fg": "#ecf0f1",
    "btn_national": "#e67e22",
    "btn_national_hover": "#d35400",
    "btn_province": "#3498db",
    "btn_province_hover": "#2980b9",
    "btn_text": "white",
}

FONT_TITLE = ("Microsoft YaHei", 14, "bold")
FONT_SEC = ("Microsoft YaHei", 11, "bold")
FONT_BTN = ("Microsoft YaHei", 10)
FONT_LABEL = ("Microsoft YaHei", 10)


class App:
    def __init__(self, root, df):
        self.root = root
        self.df = df
        root.title("2026 软科中国大学排名分析系统")
        root.geometry("1280x800")
        root.configure(bg=COLORS["bg"])

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", font=FONT_BTN, padding=6)
        style.configure("TCombobox", font=FONT_LABEL, padding=4)

        self.province_var = tk.StringVar(value="广东")
        self._build_ui()

    def _build_ui(self):
        # ========== 左侧控制面板 ==========
        left = tk.Frame(self.root, width=230, bg=COLORS["left_bg"])
        left.pack(side=tk.LEFT, fill=tk.Y, padx=0, pady=0)
        left.pack_propagate(False)

        tk.Label(left, text="控制面板", bg=COLORS["left_bg"], fg=COLORS["left_fg"],
                 font=FONT_TITLE).pack(pady=15)

        # 省份选择
        tk.Label(left, text="选择省份", bg=COLORS["left_bg"], fg=COLORS["left_fg"],
                 font=FONT_LABEL).pack(pady=(5, 0))
        provinces = sorted(self.df["省市"].unique())
        ttk.Combobox(left, textvariable=self.province_var,
                     values=provinces, state="readonly").pack(pady=5, padx=15, fill=tk.X)

        # ----- 高级筛选 -----
        ttk.Separator(left, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=15, pady=5)
        tk.Label(left, text="▎高级筛选", bg=COLORS["left_bg"], fg="#2ecc71",
                 font=FONT_SEC).pack(anchor="w", padx=20)

        # 标签复选框
        self.tag_vars = {
            "985": tk.BooleanVar(value=False),
            "211": tk.BooleanVar(value=False),
            "双一流": tk.BooleanVar(value=False),
        }
        cb_frame = tk.Frame(left, bg=COLORS["left_bg"])
        cb_frame.pack(pady=2)
        for label, var in self.tag_vars.items():
            tk.Checkbutton(cb_frame, text=label, variable=var,
                           bg=COLORS["left_bg"], fg=COLORS["left_fg"],
                           font=FONT_LABEL, selectcolor=COLORS["left_bg"],
                           activebackground=COLORS["left_bg"],
                           activeforeground=COLORS["left_fg"]
                           ).pack(side=tk.LEFT, padx=4)

        tk.Button(left, text="标签筛选", command=self.filter_by_tags,
                  bg="#2ecc71", fg=COLORS["btn_text"],
                  font=FONT_BTN, bd=0, padx=10, pady=4,
                  activebackground="#27ae60", activeforeground="white",
                  cursor="hand2").pack(pady=3, padx=15, fill=tk.X)

        # 城市与类型下拉框
        self.city_var = tk.StringVar(value="全部")
        cities = ["全部"] + sorted(self.df["省市"].unique())
        tk.Label(left, text="城市", bg=COLORS["left_bg"], fg=COLORS["left_fg"],
                 font=FONT_LABEL).pack(pady=(5, 0))
        ttk.Combobox(left, textvariable=self.city_var,
                     values=cities, state="readonly").pack(pady=2, padx=15, fill=tk.X)

        self.type_var = tk.StringVar(value="全部")
        types = ["全部"] + sorted(self.df["类型"].unique())
        tk.Label(left, text="类型", bg=COLORS["left_bg"], fg=COLORS["left_fg"],
                 font=FONT_LABEL).pack(pady=(5, 0))
        ttk.Combobox(left, textvariable=self.type_var,
                     values=types, state="readonly").pack(pady=2, padx=15, fill=tk.X)

        tk.Button(left, text="城市/类型筛选", command=self.filter_by_city_type,
                  bg="#2ecc71", fg=COLORS["btn_text"],
                  font=FONT_BTN, bd=0, padx=10, pady=4,
                  activebackground="#27ae60", activeforeground="white",
                  cursor="hand2").pack(pady=3, padx=15, fill=tk.X)

        # ----- 全国分析模块 -----
        ttk.Separator(left, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=15, pady=10)
        tk.Label(left, text="▎全国分析", bg=COLORS["left_bg"], fg="#e67e22",
                 font=FONT_SEC).pack(anchor="w", padx=20)

        btns_national = [
            ("精英高校对比", self.show_elite_all),
            ("前100数量对比", self.show_top100_all),
            ("综合实力气泡图", self.show_bubble_all),
            ("全国类型占比", self.show_national_type_pie),   # 新增按钮
        ]
        for text, cmd in btns_national:
            btn = tk.Button(left, text=text, command=cmd,
                            bg=COLORS["btn_national"], fg=COLORS["btn_text"],
                            font=FONT_BTN, bd=0, padx=10, pady=6,
                            activebackground=COLORS["btn_national_hover"],
                            activeforeground="white", cursor="hand2")
            btn.pack(pady=3, padx=15, fill=tk.X)

        # ----- 省份分析模块 -----
        ttk.Separator(left, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=15, pady=10)
        tk.Label(left, text="▎省份分析", bg=COLORS["left_bg"], fg="#3498db",
                 font=FONT_SEC).pack(anchor="w", padx=20)

        btns_province = [
            ("省内高校列表", self.show_province_table),
            ("省份总分柱状图", self.show_province_scores),
            ("省内精英数量", self.show_province_elite),
            ("省内类型占比", self.show_province_type_pie),   # 替换了原来的前100数量对比
        ]
        for text, cmd in btns_province:
            btn = tk.Button(left, text=text, command=cmd,
                            bg=COLORS["btn_province"], fg=COLORS["btn_text"],
                            font=FONT_BTN, bd=0, padx=10, pady=6,
                            activebackground=COLORS["btn_province_hover"],
                            activeforeground="white", cursor="hand2")
            btn.pack(pady=3, padx=15, fill=tk.X)

        # ========== 右侧区域 ==========
        right = tk.Frame(self.root, bg=COLORS["bg"])
        right.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH)

        # 图表展示区
        self.chart_frame = tk.Frame(right, bg="white", bd=1, relief=tk.SOLID)
        self.chart_frame.place(relx=0.02, rely=0.02, relwidth=0.96, relheight=0.65)

        # 数据表格区
        table_frame = tk.Frame(right, bg="white", bd=1, relief=tk.SOLID)
        table_frame.place(relx=0.02, rely=0.70, relwidth=0.96, relheight=0.28)

        cols = ("高校名称", "全国排名", "省内排名", "总分", "层次")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=8)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=110, anchor="center")
        self.tree.column("高校名称", width=200, anchor="w")

        vsb = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=(5, 0), pady=5)
        vsb.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 5), pady=5)

        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        tk.Label(self.root, textvariable=self.status_var, bg=COLORS["left_bg"],
                 fg=COLORS["left_fg"], font=("Microsoft YaHei", 9), anchor="w"
                 ).pack(side=tk.BOTTOM, fill=tk.X)

    # ---------- 表格与图表操作方法 ----------
    def _clear_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def _show_table(self, data_df, show_prov_rank=False):
        self._clear_table()
        for _, row in data_df.iterrows():
            self.tree.insert("", tk.END, values=(
                row.get("中文名", ""),
                row.get("排名", ""),
                row.get("省内排名", "") if show_prov_rank else "",
                row.get("总分", ""),
                row.get("层次", ""),
            ))
        self.status_var.set(f"显示 {len(data_df)} 条数据")

    def _draw(self, fig):
        for w in self.chart_frame.winfo_children():
            w.destroy()
        canvas = FigureCanvasTkAgg(fig, self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(expand=True, fill=tk.BOTH, padx=5, pady=5)
        self.status_var.set("图表已绘制")

    # ====== 全国分析按钮回调 ======
    def show_elite_all(self):
        self._draw(plot_elite_provinces(self.df))

    def show_top100_all(self):
        self._draw(plot_top100_provinces(self.df))

    def show_bubble_all(self):
        self._draw(plot_bubble_all(self.df))

    def show_national_type_pie(self):                 # 新增回调
        self._draw(plot_national_type_pie(self.df))

    # ====== 省份分析按钮回调 ======
    def show_province_table(self):
        try:
            prov_data = get_province_data(self.df, self.province_var.get())
            self._show_table(prov_data, show_prov_rank=True)
        except Exception as e:
            messagebox.showerror("错误", str(e))

    def show_province_scores(self):
        try:
            self._draw(plot_province_scores(self.df, self.province_var.get()))
        except Exception as e:
            messagebox.showerror("错误", str(e))

    def show_province_elite(self):
        try:
            self._draw(plot_province_elite(self.df, self.province_var.get()))
        except Exception as e:
            messagebox.showerror("错误", str(e))

    def show_province_type_pie(self):                 # 新增回调
        try:
            self._draw(plot_province_type_pie(self.df, self.province_var.get()))
        except Exception as e:
            messagebox.showerror("错误", str(e))

    def show_province_elite_pie(self):
        try:
            self._draw(plot_province_elite_pie(self.df, self.province_var.get()))
        except Exception as e:
            messagebox.showerror("错误", str(e))

    # ====== 高级筛选回调 ======
    def filter_by_tags(self):
        selected = [label for label, var in self.tag_vars.items() if var.get()]
        if not selected:
            messagebox.showwarning("提示", "请至少勾选一个标签（985/211/双一流）")
            return
        result = filter_by_labels(self.df, selected, self.province_var.get())
        self._show_table(result, show_prov_rank=False)
        self.status_var.set(f"标签筛选：{'/'.join(selected)}，共 {len(result)} 条数据")

    def filter_by_city_type(self):
        city = self.city_var.get()
        type_name = self.type_var.get()
        if city == "全部" and type_name == "全部":
            messagebox.showwarning("提示", "请至少选择城市或类型")
            return
        result = filter_by_city_type(self.df, city, type_name)
        self._show_table(result, show_prov_rank=False)
        self.status_var.set(f"城市/类型筛选，共 {len(result)} 条数据")