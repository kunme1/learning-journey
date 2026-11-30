# 读文件

"""
路径写法：

    相对路径：从当前文件所在目录开始查找（）
        . ：当前目录 ---> ./resources/望庐山瀑布.txt   ./ 可以省略
        ..：上一级目录 ---> ../第2章/file/寻隐者不遇.txt ---> ../../第2章/file/寻隐者不遇.txt

    绝对路径：从文件系统根目录开始查找，文件位置的完整路径（注意：反斜杠在字符串中表示的是转义字符，\n \t）
        方式一：D:\\Python-Project\\py_project01\\第3章\\resources\\望庐山瀑布.txt
        方式二：D:/Python-Project/py_project01/第3章/resources/望庐山瀑布.txt
"""

# 读文件
with open("d:/专业技能/learning-journey/python/黑马python+AI/p8 AI应用/100-119 实战/119 知识扩展/望庐山瀑布.txt", "r", encoding="utf-8") as f:
    content = f.read()
    print(content)


# 写文件
# a: append，追加内容；w: write，覆盖内容；----> 文件不存在，则创建文件；
with open ("d:/专业技能/learning-journey/python/黑马python+AI/p8 AI应用/100-119 实战/119 知识扩展/望庐山瀑布.txt", "a"  , encoding="utf-8") as f:
    f.write("1111\n\n")
    f.write("2222\n")
    f.write("111。\n")
    f.write("举头望明月，\n")
    f.write("低头思故乡。\n")