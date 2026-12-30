"""工作台离线核查。运行 Python 测试、兼容示例复算及可选的 Node 页面逻辑回归。"""
from pathlib import Path
import shutil
import subprocess
import sys


def main():
    here = Path(__file__).resolve().parent
    for task in (['-m','unittest','discover','-s','.','-p','test_*.py'],['audit.py']):
        subprocess.run([sys.executable,'-B','-E','-s','-S','-X','utf8',*task],cwd=here,check=True)
    node=shutil.which('node')
    if node and subprocess.run([node,'-e','process.exit(+process.versions.node.split(".")[0] >= 18 ? 0 : 1)']).returncode==0:
        subprocess.run([node,'test_replay.cjs'],cwd=here,check=True)
    else:
        print('未检测到 Node.js 18 或更新版本，已跳过页面逻辑测试。')
    print('工作台离线核查结束，未启动模型或网络服务。')


if __name__=='__main__':
    main()
