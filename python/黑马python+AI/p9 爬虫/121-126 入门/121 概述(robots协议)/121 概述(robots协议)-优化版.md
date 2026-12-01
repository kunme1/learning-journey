# 121 概述(robots协议) · 优化笔记

> 整理日期：2026-12-01（北京时间）。本次全量重整；历史资料补齐，原学习日期未确认。可靠的问答日期另见统一复盘，不把重整日期当成原学习日期。
> 来源：[121 概述(robots协议).md](<121 概述(robots协议).md>)；[121 概述(robots协议).py](<121 概述(robots协议).py>)。
> 版本边界：截止时间 2026-12-01T03:57:30+08:00，采用触发后首次读取快照；无法还原消息发送瞬间版本。原始文件、配图保留。新增说明及建议不代表用户已执行或掌握。

![原图 image.png](<image.png>)

**图片文字版（来源：image.png）：**

流程：开始→发送请求→解析数据→清洗数据→存储数据→结束；存在下一页时，从存储阶段回到下一轮请求。清洗负责把原始字段转换为稳定格式，不能在请求未成功时照样进入成功保存。

![原图 image-1.png](<image-1.png>)

**图片文字版（来源：image-1.png）：**

robots示例（按可辨认内容转写）：
```text
User-agent: *
Disallow: /wp-admin/
Allow: /wp-admin/admin-ajax.php
Sitemap: https://www.tiobe.com/sitemap_index.xml
Crawl-delay: 5

User-agent: Wandoujia Spider
Disallow: /

User-agent: Mediapartners-Google
Disallow: /subject_search
Disallow: /amazon_search
Disallow: /search
Disallow: /group/search
```
补充：Crawl-delay是扩展指令，不是所有客户端都支持。此处为截图示例，不宣称当前站点配置相同。

访问网站,域名后面加上robots.txt
![原图 image-2.png](<image-2.png>)

**图片文字版（来源：image-2.png）：**

浏览器中的robots.txt包含多个User-agent分组，可辨认Baiduspider、Googlebot、MSNBot、Baiduspider-image、YoudaoBot及Sogou系列。可辨认的Disallow路径有/baidu、/ulink?、/link?、/home/news/data/等；密集小字的其余路径不能可靠确认，不补写为完整规则。

### 补充与纠正：robots的技术含义

robots.txt通常位于站点根路径，用User-agent分组，以Allow/Disallow描述路径规则；Sitemap帮助发现站点地图。Crawl-delay属于扩展，并非RFC9309核心指令；是否支持取决于客户端。

截图是当时的规则示例，不据此声称当前站点规则未变化。User-agent分组与HTTP请求头的User-Agent有关联但不是同一条配置。

## 对应练习：代码、执行过程与改写


截图是当时的规则示例，不据此声称当前站点规则未变化。User-agent分组与HTTP请求头的User-Agent有关联但不是同一条配置。


### 命名检查


已检查英文拼写、数据含义、缩写、大小写与下划线、单位、关键字与内置名遮蔽。未发现需要修改的问题；短教学名保留，不擅自改写姓名、账号等示例数据。


### [121 概述(robots协议).py](<121 概述(robots协议).py>)


当前没有活动语句；注释中的练习不执行。原稿代码照录，不假称已有运行结果。

原始文件为空，没有可执行代码。


**表达与逻辑：**未发现需要修改的问题；保留当前教学写法。没有为凑文件另造优化脚本。


### 效率与验证边界


当前材料未发现值得专门优化的算法或数据结构瓶颈；命名、注释和排版不自动构成提速。未进行性能基准。


本批对源码与建议脚本做语法检查；受控运行结果、输入覆盖及未测项目统一列于本批复盘。未运行的输出只作推导，不标成实测。

# # 小结
![原图 image-3.png](<image-3.png>)

**图片文字版（来源：image-3.png）：**

|字段|图中作用|边界|
|---|---|---|
|User-agent|指定规则对应的爬虫|不是HTTP头本身|
|Disallow|不允许抓取的路径|按规则匹配，不凭肉眼猜|
|Allow|允许路径|与更具体规则配合|
|Sitemap|站点地图入口|不保证完整列出所有页面|
|Crawl-delay|请求间隔|扩展指令，支持情况不同|


## 参考与补漏

- [模块20_网络机器人：网络爬虫基础、网页结构与Xpath解析_精读全书.md](<../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/textbooks/模块20_网络机器人：网络爬虫基础、网页结构与Xpath解析_精读全书.md>)：网络爬虫开发合规与 Robots 协议规范（本课P121对应内容）
- [笔记12_网络机器人网络爬虫基础网页结构与Xpath解析_笔记.md](<../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/notes/笔记12_网络机器人网络爬虫基础网页结构与Xpath解析_笔记.md>)：网络数据采集机制与网络机器人运行流程（本课P121对应内容）

已对照本课概念、语法参数、执行过程、案例与边界；主线中补齐了“robots的技术含义”的易混点。参考包为Video2Book二次整理，程序行为和接口边界以本稿纠正及验证为准；同模块后续章节不据此计作已学内容。图片文字版保留图片原意，补充与纠正另行标识。未声称重听原视频。
