import requests
import pandas as pd
import os

CSV_FILENAME = "data.csv"
API_URL = "https://www.shanghairanking.cn/api/pub/v1/bcur?bcur_type=11&year=2025"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

# 检查是否已有数据文件
if os.path.exists(CSV_FILENAME):
    print(f"检测到文件「{CSV_FILENAME}」已存在，跳过爬取。")
    print("如需重新爬取，请先删除或重命名该文件。")
    exit(0)

print("开始爬取软科中国大学排名（通过 API 获取全部 589 所高校）...")

try:
    resp = requests.get(API_URL, headers=headers, timeout=15)
    if resp.status_code != 200:
        print(f"请求失败，状态码：{resp.status_code}")
        exit(1)

    data = resp.json()
    rankings = data["data"]["rankings"]

    universities = []
    for item in rankings:
        # ⚠️ API 返回的字段名是英文，不是中文
        rank = item.get("ranking", "")                 # ✅ 排名
        name_cn = item.get("univNameCn", "")           # ✅ 中文名
        name_en = item.get("univNameEn", "")           # ✅ 英文名
        province = item.get("province", "")            # ✅ 省市
        category = item.get("univCategory", "")        # ✅ 类型
        score = item.get("score", "")                  # ✅ 总分
        tags = "/".join(item.get("univTags", []))      # ✅ 层次（如 "双一流/985/211"）

        universities.append([rank, name_cn, name_en, province, category, score, tags])

    # 保存 CSV，列名与项目其他模块保持一致
    df = pd.DataFrame(universities, columns=["排名", "中文名", "英文名", "省市", "类型", "总分", "层次"])
    df.to_csv(CSV_FILENAME, index=False, encoding="utf-8-sig")

    print(f"爬取完成！共获取 {len(universities)} 条大学数据，已保存至「{CSV_FILENAME}」")

except Exception as e:
    print(f"爬取出错：{e}")