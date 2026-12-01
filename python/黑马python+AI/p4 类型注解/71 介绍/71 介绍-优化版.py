# 原文件：71 介绍.py
# 配套笔记：71 介绍-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 变量定义 - 未指定类型注解 ---> 类型推断
a = 596
score = 98.5
hobby = "Python"
flag = True
pic = None

names = ["A", "C", "E"]
phones = {"13309091111", "15209101902", "18809019201"}
options = {"count": 2, "total": 10}
goods = ("手机", 6999, 1)

names.append("X")
names.append(10023)
names.append(10023.0)

# python 是动态语言
print(names)



# 变量定义 - 指定类型注解
a2: int = 596
score2: float = 98.5
hobby2: str = "Python"
flag2: bool = True
pic2: None = None

names2: list[str | int] = ["A", "C", "E"]# or 根据真值选择并返回操作数
phones2: set[str] = {"13309091111", "15209101902", "18809019201"}
options2: dict[str, int] = {"count": 2, "total": 10}
goods2: tuple[str, int, int] = ("手机", 6999, 1)

names2.append("X")
names2.append(10023)
names2.append(10023.0)

# 原复用total作资格门槛改为subtotal与payable分离；新增生成器与校验；修复满额扣券后失去积分资格；新增叠加不为负约定，正常原样例保持。
def calc_order_cost(*args, coupon=0, score=0, express=0.0):
    """按原商品小计判断满5000；券和积分分开核对资格。"""
    if coupon < 0 or score < 0 or express < 0:
        raise ValueError("优惠、积分和运费不能为负")
    if any(price < 0 or quantity < 0 for _, price, quantity in args):
        raise ValueError("价格和数量不能为负")
    # 原金额列表只用于sum；生成器不创建一次性中间列表，时间仍O(n)。
    subtotal = sum(price * quantity for _, price, quantity in args)
    payable = subtotal
    # 原total扣券后再判断积分门槛，会错误失去资格；门槛固定依据subtotal。
    if subtotal >= 5000:
        if coupon <= subtotal:
            payable -= coupon
        points_discount = score // 100
        if points_discount <= subtotal:
            # 补充约定：优惠叠加不产生负货款；最多抵扣剩余待付。
            payable -= min(points_discount, payable)
    return payable + express

# 测试
total = calc_order_cost(("鼠标", 188, 2), ("键盘", 388, 1), ("手机", 3999, 1), coupon=10, score=4000, express=9.9)
print(total)

total = calc_order_cost(("鼠标", 188, 2), ("键盘", 388, 1), ("手机", 6999, 1), coupon=10, score=4000, express=9.9)
print(total)
total = calc_order_cost(("鼠标", 188, 2), ("键盘", 388, 1), ("手机", 6999, 1), express=9.9)
print(total)
