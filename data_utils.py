"""
数据处理模块：加载、清洗、统计分析函数。
"""
import pandas as pd

def load_data(filepath="data.csv"):
    """加载 CSV 数据，返回清洗后的 DataFrame"""
    df = pd.read_csv(filepath, encoding="utf-8")
    df["排名"] = pd.to_numeric(df["排名"], errors="coerce")
    df["总分"] = pd.to_numeric(df["总分"], errors="coerce")
    df.dropna(subset=["排名", "中文名", "省市"], inplace=True)
    df.drop_duplicates(subset=["中文名"], inplace=True)
    return df

def get_province_data(df, province, add_rank=True):
    """筛选指定省份的高校，并添加省内排名列"""
    prov = df[df["省市"] == province].copy()
    if prov.empty:
        raise ValueError(f"省份 '{province}' 不存在或无数据")
    prov["省内排名"] = prov["排名"].rank(method="dense").astype(int)
    prov.sort_values("排名", inplace=True)
    return prov

def elite_counts_all(df):
    """返回各省 985、211、双一流 高校数量 DataFrame，列：省市、985、211、双一流"""
    def highest(t):
        if pd.isna(t): return "其他"
        t = str(t)
        if "985" in t: return "985"
        if "211" in t: return "211"
        if "双一流" in t: return "双一流"
        return "其他"
    df = df.copy()
    df["层次简"] = df["层次"].apply(highest)
    elite = df[df["层次简"] != "其他"].groupby(["省市", "层次简"]).size().unstack(fill_value=0)
    for col in ["985", "211", "双一流"]:
        if col not in elite.columns:
            elite[col] = 0
    return elite.reset_index().rename(columns={"省市": "省份"})

def top100_counts(df):
    """返回各省进入前 100 名的高校数量，DataFrame 列：省份、前100数量"""
    return df[df["排名"] <= 100].groupby("省市").size().reset_index(name="前100数量").rename(columns={"省市": "省份"})

def province_stats(df):
    """返回各省综合统计：高校数、平均总分、前100数量"""
    cnt = df.groupby("省市").size().rename("高校总数")
    avg = df.groupby("省市")["总分"].mean().rename("平均总分")
    top100 = df[df["排名"] <= 100].groupby("省市").size().rename("前100数量")
    stats = pd.concat([cnt, avg, top100], axis=1).fillna(0).reset_index().rename(columns={"省市": "省份"})
    return stats

def filter_by_labels(df, labels, province=None):
    """按标签（985/211/双一流）筛选高校，可选按省份进一步过滤"""
    mask = df["层次"].fillna("").apply(
        lambda t: any(label in str(t).split("/") for label in labels)
    )
    result = df[mask].copy()
    if province and province != "全部":
        result = result[result["省市"] == province]
    return result.sort_values("排名")

def filter_by_city_type(df, city=None, type_name=None):
    """按城市和类型筛选高校（数据无城市列时用省市代替）"""
    result = df.copy()
    if city and city != "全部":
        result = result[result["省市"] == city]
    if type_name and type_name != "全部":
        result = result[result["类型"] == type_name]
    return result.sort_values("排名")