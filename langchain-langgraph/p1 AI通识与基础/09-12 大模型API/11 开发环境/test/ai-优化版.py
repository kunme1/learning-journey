"""学习改写，来源 ai.py，说明见上级《11 开发环境-优化版.md》。"""
import os

from openai import OpenAI


def main() -> None:
    # 原 ai.py 第 4–7 行直接用 getenv 初始化客户端。读取一次并明确缺少配置时的提示。
    # 行为差异：空或未定义的值在构造客户端前给出可定位的错误，且不会打印 Key。
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise RuntimeError("请在当前 Python 进程中配置 DEEPSEEK_API_KEY")

    client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
    print("🚀 正在调用大模型...")
    completion = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是一名友好的AI助教。"},
            {"role": "user", "content": "你好，你是谁？"},
        ],
        stream=False,
    )
    print(completion.choices[0].message.content)


# 原脚本导入时就发请求。直接运行时仍发一次，导入时只定义 main。
if __name__ == "__main__":
    main()
