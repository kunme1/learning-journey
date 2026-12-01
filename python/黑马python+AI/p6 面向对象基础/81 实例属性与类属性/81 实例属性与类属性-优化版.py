# 原文件：81 实例属性与类属性.py
# 配套笔记：81 实例属性与类属性-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# ---------------------------- 实例属性 与 类属性 ----------------------------

class Car:
    # 类属性(所有实例对象共享的)
    wheel = 4# 轮胎数量
    tax_rate = 0.1# 购置税税率


    def __init__(self, c_color, c_brand, c_name, c_price):
        # 实例属性
        self.color = c_color
        self.brand = c_brand
        self.name = c_name
        self.price = c_price
        self.wheel = 2# 通过实例对象,在查找属性时,会先查找实例属性;不存在再查找类属性

    def running(self):
        print(f"{self.brand} {self.name} 正在高速行驶中....")

    # 将未关联类属性的固定费率默认值改为None哨兵并读取self.tax_rate；显式传rate计算保持；省略时随类属性或实例遮蔽值变化，原轮胎遮蔽实验保留。
    def total_cost(self, discount, rate=None):
        # 原rate=0.1固定在定义时；None哨兵表示本次读取类/实例实际税率。
        if rate is None:
            rate = self.tax_rate
        return self.price * discount + rate * self.price


# 测试
c1 = Car("白色", "BYD", "汉", 180000)
print(c1.wheel)

# 通过类名访问类属性
print(Car.wheel)

c2 = Car("黑色", "Tesla", "Model Y", 260000)
print(c2)
