"""来源：112 文件操作(json).py
配套笔记：112 文件操作(json)-优化版.md
整理日期：2026-11-28；原始练习保留。
"""

import json
from pathlib import Path

# 原两处重复硬编码路径；data_path复用脚本同目录。
data_path = Path(__file__).resolve().parent / "user.json"

# 写入json数据文件
user = {
    "name": "张三",
    "age": 18,
    "gender": "男",
    "hobby": ["看电影", "听音乐", "看小说"]
}

with open(data_path, "w", encoding="utf-8") as json_file:  # 创建json文件
    # ensure_ascii只控制非ASCII字符转义；真正的UTF-8编码由open指定。
    # indent: 会在输出的json数据中添加缩进(格式化)
    json.dump(user, json_file, ensure_ascii=False, indent = 2)


# 读取json数据文件
with open(data_path, "r", encoding="utf-8") as json_file:  # 创建json文件
    # 原读取覆盖user；loaded_user明确这是读回的数据，不改JSON字段。
    loaded_user = json.load(json_file)
    print(loaded_user)
    print(type(loaded_user))