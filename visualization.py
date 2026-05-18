import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

def plot_elite_provinces(df):
    """全国分析：各省 985/211/双一流 数量分组柱状图（仅显示三类总和 ≥2 的省份）"""
    from data_utils import elite_counts_all
    elite = elite_counts_all(df)
    elite["合计"] = elite["985"] + elite["211"] + elite["双一流"]
    elite = elite[elite["合计"] >= 2].sort_values("合计", ascending=False)

    fig, ax = plt.subplots(figsize=(12, 6))
    x = np.arange(len(elite))
    w = 0.25
    ax.bar(x - w, elite["985"], w, label="985", color="#e74c3c")
    ax.bar(x,     elite["211"], w, label="211", color="#3498db")
    ax.bar(x + w, elite["双一流"], w, label="双一流", color="#2ecc71")
    ax.set_xticks(x)
    ax.set_xticklabels(elite["省份"], rotation=45)
    ax.set_ylabel("高校数量")
    ax.set_title("各省精英高校数量对比（985 / 211 / 双一流）")
    ax.legend()
    fig.tight_layout()
    return fig

def plot_top100_provinces(df):
    """全国分析：各省进入软科前100名的高校数量（水平柱状图，Top15省份）"""
    from data_utils import top100_counts
    top = top100_counts(df).nlargest(15, "前100数量").sort_values("前100数量")
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.barh(top["省份"], top["前100数量"], color="#ff7f0e")
    ax.set_xlabel("前100名高校数量")
    ax.set_title("各省进入全国前100名高校数量（Top15）")
    ax.invert_yaxis()
    fig.tight_layout()
    return fig

def plot_bubble_all(df):
    """全国分析：省份综合实力气泡图（x=高校总数，y=平均总分，大小=前100数量）"""
    from data_utils import province_stats
    stats = province_stats(df)
    fig, ax = plt.subplots(figsize=(12, 7))
    for _, row in stats.iterrows():
        ax.scatter(row["高校总数"], row["平均总分"], s=row["前100数量"]*30 + 10, alpha=0.6, edgecolors='k')
        ax.text(row["高校总数"], row["平均总分"], row["省份"], ha='center', va='center', fontsize=8)
    ax.set_xlabel("高校总数")
    ax.set_ylabel("平均总分")
    ax.set_title("省份综合实力气泡图（气泡大小 = 前100名高校数量）")
    fig.tight_layout()
    return fig

def plot_province_scores(df, province):
    """省份分析：指定省份高校总分水平柱状图（Top20）"""
    from data_utils import get_province_data
    prov = get_province_data(df, province)
    top = prov.nlargest(20, "排名").sort_values("总分", ascending=True)
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.barh(top["中文名"], top["总分"], color="#3498db")
    ax.set_xlabel("总分")
    ax.set_title(f"{province} 高校总分排名（Top20）")
    ax.invert_yaxis()
    fig.tight_layout()
    return fig

def plot_province_elite(df, province):
    """省份分析：该省内部 985/211/双一流 数量柱状图"""
    from data_utils import get_province_data
    prov = get_province_data(df, province, add_rank=False)
    def classify(t):
        if pd.isna(t): return "其他"
        t = str(t)
        if "985" in t: return "985"
        if "211" in t: return "211"
        if "双一流" in t: return "双一流"
        return "其他"
    counts = prov["层次"].apply(classify).value_counts()
    for label in ["985", "211", "双一流"]:
        if label not in counts:
            counts[label] = 0
    counts = counts[["985", "211", "双一流"]]

    fig, ax = plt.subplots(figsize=(5, 4))
    bars = ax.bar(counts.index, counts.values, color=["#e74c3c", "#3498db", "#2ecc71"])
    ax.set_title(f"{province} 精英高校数量")
    ax.set_ylabel("数量")
    fig.tight_layout()
    return fig

def plot_province_top100_compare(df, province):
    """省份分析：该省前100数量与其他省份对比，突出显示所选省份"""
    from data_utils import top100_counts
    top = top100_counts(df)
    top = top.set_index("省份")["前100数量"].sort_values(ascending=False)
    # 取前15个省份（保证所选省份在内）
    if province not in top.index:
        top[province] = 0
    top15 = top.nlargest(15, keep="all").sort_values()

    colors = ["#ff7f0e" if p != province else "#e74c3c" for p in top15.index]
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.barh(top15.index, top15.values, color=colors)
    ax.set_xlabel("前100名高校数量")
    ax.set_title(f"各省前100名高校数量对比（{province} 高亮）")
    ax.invert_yaxis()
    fig.tight_layout()
    return fig



def plot_national_type_pie(df):
    """全国分析：全国高校各类型占比饼图"""
    type_counts = df["类型"].value_counts()
    fig, ax = plt.subplots(figsize=(7, 7))
    wedges, texts, autotexts = ax.pie(
        type_counts.values,
        labels=type_counts.index,
        autopct='%1.1f%%',
        startangle=140,
        colors=plt.cm.Set3.colors[:len(type_counts)],
        pctdistance=0.85
    )
    # 调整百分比文字大小
    for at in autotexts:
        at.set_fontsize(9)
    ax.set_title("全国高校类型占比")
    fig.tight_layout()
    return fig


def plot_province_type_pie(df, province):
    """省份分析：指定省份内高校各类型占比饼图"""
    prov_df = df[df["省市"] == province].copy()
    if prov_df.empty:
        raise ValueError(f"省份 '{province}' 无数据")
    type_counts = prov_df["类型"].value_counts()
    fig, ax = plt.subplots(figsize=(7, 7))
    wedges, texts, autotexts = ax.pie(
        type_counts.values,
        labels=type_counts.index,
        autopct='%1.1f%%',
        startangle=140,
        colors=plt.cm.Pastel1.colors[:len(type_counts)],
        pctdistance=0.85
    )
    for at in autotexts:
        at.set_fontsize(9)
    ax.set_title(f"{province} 高校类型占比")
    fig.tight_layout()
    return fig



def plot_province_elite_pie(df, province):
    """省份分析：省内 985/211/双一流 高校数量占比饼图"""
    prov_df = df[df["省市"] == province].copy()
    if prov_df.empty:
        raise ValueError(f"省份 '{province}' 无数据")
    
    def classify(t):
        if pd.isna(t): return "其他"
        t = str(t)
        if "985" in t: return "985"
        if "211" in t: return "211"
        if "双一流" in t: return "双一流"
        return "其他"
    
    prov_df["层次简"] = prov_df["层次"].apply(classify)
    elite = prov_df[prov_df["层次简"] != "其他"]
    counts = elite["层次简"].value_counts()
    
    fig, ax = plt.subplots(figsize=(6, 6))
    colors = ["#e74c3c", "#3498db", "#2ecc71"]
    wedges, texts, autotexts = ax.pie(
        counts.values,
        labels=counts.index,
        autopct='%1.1f%%',
        startangle=140,
        colors=colors[:len(counts)],
        pctdistance=0.85
    )
    for at in autotexts:
        at.set_fontsize(10)
    ax.set_title(f"{province} 985/211/双一流 占比")
    fig.tight_layout()
    return fig