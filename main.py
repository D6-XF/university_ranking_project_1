"""
程序入口：检查数据文件，必要时运行爬虫，然后启动 GUI。
"""
import os
import sys
import subprocess
import tkinter as tk
from data_utils import load_data

DATA_FILE = "data.csv"

def main():
    # 如果没有数据文件，运行爬虫脚本
    if not os.path.exists(DATA_FILE):
        print("未找到 data.csv，正在运行爬虫...")
        # 执行 crawler.py
        result = subprocess.run(
            [sys.executable, "crawler.py"],
            capture_output=False,
            cwd=os.path.dirname(os.path.abspath(__file__))
        )
        if not os.path.exists(DATA_FILE):
            print("爬虫执行后仍未生成 data.csv，请检查 crawler.py 是否正常运行。")
            sys.exit(1)

    try:
        df = load_data(DATA_FILE)
        print(f"已加载 {len(df)} 条数据。")
    except Exception as e:
        print(f"数据加载失败: {e}")
        sys.exit(1)

    root = tk.Tk()
    from gui_app import App
    App(root, df)
    root.mainloop()

if __name__ == "__main__":
    main()