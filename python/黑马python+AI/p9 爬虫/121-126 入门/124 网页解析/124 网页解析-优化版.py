# 原文件：124 网页解析.py
# 配套笔记：124 网页解析-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
from lxml import html


# 读取 html 文件
with open( "D:\\专业技能\\仙逆\\仙逆人物志.html", "r", encoding="utf-8")as f:
    html_text = f.read()

    # 解析html文本,将其转换为一个文档对象
    doc = html.fromstring(html_text)

    # 解析表头 - xpath语法
    th_list = doc.xpath("//table/thead/tr/th/text()")
    print(th_list)

    # # 解析表格中的数据 - xpath语法
    # td_list = doc.xpath("//table/tbody/tr[1]/td/text()")# tr[1] 表示第一行
    # print(td_list)

    # 获取所有行数据
    tr_list = doc.xpath("//table/tbody/tr")
    for tr in tr_list:
        # 原直接td/text()漏掉图片单元格，逐td保留空列；列数与表头对应；嵌套文本合并，空图片列保留空串。
        td_list = [cell.xpath("normalize-space(string(.))") for cell in tr.xpath("./td")]
        print(td_list)
