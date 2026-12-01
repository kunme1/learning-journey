# 原文件：70 案例2.py
# 配套笔记：70 案例2-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
"""
案例2：定义一个用于根据传入的一批商品信息（商品名、价格、数量）、优惠（优惠券、积分抵扣）、运费信息计算订单的总金额的函数。

具体规则如下：
    1. 优惠券需要商品金额满5000才可以使用，且优惠券金额不能超过商品总价。
    2. 积分抵扣需要商品总金额满5000才可以使用，100积分抵扣1元（且抵扣金额不能超过商品总价，积分只能整百抵扣）。
"""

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
