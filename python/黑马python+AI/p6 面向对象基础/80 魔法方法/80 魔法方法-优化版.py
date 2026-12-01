# 原文件：80 魔法方法.py
# 配套笔记：80 魔法方法-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 原名 car → Car：类名遵循大驼峰，数据不改；同步调用点，保留数据。
class Car:
    def __init__(self, c_color, c_brand, c_name, c_price):
        self.color = c_color
        self.brand = c_brand
        self.name = c_name
        self.price = c_price
        print("Car类型的对象初始化完毕,对象属性已经添加完毕")

    # 定义示例方法
    def running(self):
        print(f"{self.brand}{self.name} 正在高速行驶中....")

    def total_cost(self,discount, rate = 0.1):
        """
        计算提车的总费用, 包含了两个部分: 车的价格, 税费
        
        :param self: 
        :param discount: 折扣
        :param rate: 税率
        :return: 提车的总费用
        """
        total_cost = self.price * discount + self.price * rate
        return total_cost

    def __str__(self):
        return f"{self.color} {self.brand} {self.name} {self.price}"

    def __eq__(self, other):
        # 原名字自比修复为与other比较，新增协议类型保护；同属性相等；同价异名不再错误相等；不支持类型交给比较协议。
        if not isinstance(other, Car):
            return NotImplemented
        return (self.color, self.brand, self.name, self.price) == (other.color, other.brand, other.name, other.price)

    def __lt__(self, other):
        # 比较前确认兼容类型；不支持类型走Python比较协议，不伪造大小关系。
        if not isinstance(other, Car):
            return NotImplemented
        return self.price < other.price
# 测试
c1 = Car("白色", "BYD", "汉", 180000)
print(c1)

c2 = Car("白色", "BYD", "汉", 180000)
print(c2)

print( c1 == c2 )

print( c1 > c2 )# 比大小会自动调用
