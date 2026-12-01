# 原文件：127 csv操作.py
# 配套笔记：127 csv操作-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# # csv操作 - 方式一: 文件操作的原始方式
# # 写
# 面向Excel直接打开增加UTF-8 BOM提示；CSV内容值保持，文件字节增加BOM；读取宜用utf-8-sig。
# with open("D:\\专业技能\\learning-journey\\python\\黑马python+AI\\p9 爬虫\\127-136 案例\\127 csv操作\\127 csv操作.csv", "w", encoding="utf-8-sig") as f:
#     f.write("姓名,年龄,性别,爱好\n")# 写入表头
#     f.write("小王,18,男,'football,Java'\n")# 写入数据
#     f.write("小李,18,女,Python\n")
#     f.write("小张,18,男,c++\n")
#     f.write("小王,20,男,go\n")

# # 读
# with open("D:\\专业技能\\learning-journey\\python\\黑马python+AI\\p9 爬虫\\127-136 案例\\127 csv操作\\127 csv操作.csv", "r", encoding="utf-8-sig") as f:
#     for line in f:
#         print(line.strip())

# csv操作 - 方式一: csv(推荐)
import csv

# 写
with open("D:\\专业技能\\learning-journey\\python\\黑马python+AI\\p9 爬虫\\127-136 案例\\127 csv操作\\127(1) csv操作.csv", "w", encoding="utf-8-sig", newline="") as f:# newline=""可以把open的自动换行去掉
    writer = csv.DictWriter(f, fieldnames=["姓名", "年龄", "性别", "爱好"])
    writer.writeheader() # 写入表头
    writer.writerow({"姓名": "小王", "年龄": 18, "性别": "男", "爱好": "football,Java"})# 写入数据
    writer.writerow({"姓名": "小李", "年龄": 18, "性别": "女", "爱好": "Python"})
    writer.writerow({"姓名": "小张", "年龄": 18, "性别": "男", "爱好": "c++"})
    writer.writerow({"姓名": "小王", "年龄": 20, "性别": "男", "爱好": "go"})

# 读
with open("D:\\专业技能\\learning-journey\\python\\黑马python+AI\\p9 爬虫\\127-136 案例\\127 csv操作\\127(1) csv操作.csv", "r", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    for line in reader:
        print(line)
