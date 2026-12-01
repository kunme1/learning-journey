# 原文件：112 文件操作(json).py
# 配套笔记：112 文件操作(json)-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 将固定绝对路径收敛为脚本旁独立输出；读写同一优化示例JSON，不覆盖原user.json。
import json
from pathlib import Path
output_path = Path(__file__).with_name("user-优化示例.json")

# 写入json数据文件
user = {
    "name": "张三",
    "age": 18,
    "gender": "男",
    "hobby": ["看电影", "听音乐", "看小说"]
}

with open(output_path, "w", encoding="utf-8") as f:  # 创建json文件
    # ensure_ascii: 默认为True，是否把非ASCII字符转成\u转义；文件实际编码由open的encoding决定
    # indent: 会在输出的json数据中添加缩进(格式化)
    json.dump(user, f, ensure_ascii=False, indent = 2)


# 读取json数据文件
with open(output_path, "r", encoding="utf-8") as f:  # 创建json文件
    user = json.load(f)
    print(user)
    print(type(user))
