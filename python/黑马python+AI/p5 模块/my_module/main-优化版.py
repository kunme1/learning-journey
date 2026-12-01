# 原文件：main.py
# 配套笔记：学习笔记-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 修复缺失导入，并保留上一稿列表/循环统一披萨计算的有效改进；由NameError变为正常输出；面积、成本、顺序与原公式一致，导入不执行入口。
# 原main.py未导入circle_area；同目录有文件不会自动注入函数名。
from circle_fun import circle_area

def main():
    print("======= 计算披萨成本 ========")
    # 原小中大复制三套面积、成本计算；保留上一优化版有效的列表解包循环。
    # 0.05的单位为元/平方厘米；新增尺寸只需修改数据，不声称实测提速。
    cost_per_square_cm = 0.05
    for label, radius_cm in [("小", 10), ("中", 15), ("大", 20)]:
        area_cm2 = circle_area(radius_cm)
        cost = area_cm2 * cost_per_square_cm
        print(f"{label}披萨面积：{area_cm2} cm²，成本：{cost:.1f} 元")

# 原顶层调用移入入口；直接执行输出不变，被导入不再打印。
if __name__ == "__main__":
    main()
