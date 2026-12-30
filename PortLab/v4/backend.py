"""本机同一模型权重、多个隔离的 LangChain 推理实例。仅保存显式输出。"""
from __future__ import annotations
from contextlib import contextmanager
from pathlib import Path
from importlib.metadata import version
import hashlib
import json
import os
import secrets
import socket
import subprocess
import tempfile
import time
import urllib.request
import urllib.error

# 禁止继承其他项目设置的追踪和回调；本进程不启用云端追踪。
for key in list(os.environ):
    if key.startswith(('LANGSMITH_', 'LANGCHAIN_')):os.environ.pop(key)
os.environ['LANGSMITH_TRACING']='false'
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration,ChatResult
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langsmith.run_trees import RunTree
from pydantic import PrivateAttr
from market import ACTORS

ROOT=Path(__file__).resolve().parents[1]
SERVER=ROOT/'.work/llama/llama-b13792/llama-server'
MODELS={
  'q3':('Qwen3-4B · Q4_K_M',ROOT/'.v3/Qwen3-4B-Q4_K_M.gguf','7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5'),
  'q05':('Qwen2.5-0.5B-Instruct · Q4_K_M',ROOT/'.work/qwen.gguf','74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db')}
from market import PARAMETERS,grammar
HTTP=urllib.request.build_opener(urllib.request.ProxyHandler({}))
class LocalRole(BaseChatModel):
    actor:str
    model_name:str
    _address:str=PrivateAttr()
    _access:str=PrivateAttr()
    @property
    def _llm_type(self):
        return 'qwen-gguf-private-role'
    def _generate(self,messages,stop=None,run_manager=None,**kwargs):
        trans={'human':'user','ai':'assistant','system':'system'}
        body=dict(model='local-market',messages=[dict(role=trans[m.type],content=m.content) for m in messages],**kwargs)
        req=urllib.request.Request(self._address+'/v1/chat/completions',json.dumps(body,ensure_ascii=False).encode(),
             {'Authorization':'Bearer '+self._access,'Content-Type':'application/json'})
        with HTTP.open(req,timeout=150) as r:data=json.load(r)
        choice=data['choices'][0]
        raw=choice['message'].get('content') or ''
        u=data['usage']
        msg=AIMessage(content=raw,usage_metadata=dict(input_tokens=u['prompt_tokens'],output_tokens=u['completion_tokens'],total_tokens=u['total_tokens']),
                      response_metadata=dict(finish=choice.get('finish_reason',''),model=self.model_name))
        return ChatResult(generations=[ChatGeneration(message=msg)])

class LocalAgents:
    graph=True
    def __init__(self,model,address,key):
        self.model=model
        self.roles={}
        for code in ACTORS:
            chat=LocalRole(actor=code,model_name=model,cache=False)
            chat._address=address;chat._access=key
            self.roles[code]=(ChatPromptTemplate.from_messages([MessagesPlaceholder('dialog')]),chat)
    def __call__(self,actor,messages,schema,seed,*,output_grammar=None,**meta):
        prompt,model=self.roles[actor]
        params=dict(PARAMETERS,seed=seed,grammar=output_grammar or grammar(schema))
        trace=RunTree(name=ACTORS[actor]+'自主行动',run_type='chain',inputs=dict(actor=actor,**meta),project_name='trade-lab-offline')
        child=trace.create_child(name=self.model,run_type='llm',inputs=dict(messages=messages,parameters=params))
        begin=time.perf_counter()
        raw='';tokens={};error=None;finish=None
        try:
            out=(prompt|model.bind(**params)).invoke({'dialog':messages},config={'run_name':ACTORS[actor]+'自主决策'})
            raw=out.content;tokens=out.usage_metadata;finish=out.response_metadata.get('finish')
            if finish=='length':error='模型输出截断'
            child.end(outputs=dict(raw=raw,usage=tokens,finish=finish))
        except Exception as e:
            error='本机推理失败 '+type(e).__name__
            if isinstance(e,urllib.error.HTTPError):error+=f' HTTP {e.code}'
            child.end(error=error)
        trace.end(outputs={'raw':raw},error=error)
        return dict(messages=messages,raw=raw,seed=seed,ms=round(1000*(time.perf_counter()-begin),2),
                    tokens=tokens,error=error,trace=str(trace.trace_id),run=str(child.id),model=self.model,
                    start=child.start_time.isoformat(),end=child.end_time.isoformat(),finish=finish,
                    params=params)
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for part in iter(lambda:f.read(4*1024*1024),b''):h.update(part)
    return h.hexdigest()

@contextmanager
def service(kind='q3',model_path=None,exe=None):
    title,weights,expected=MODELS[kind]
    weights=Path(model_path or os.environ.get('THREE_PARTY_MODEL',weights)).resolve()
    binary=Path(exe or os.environ.get('THREE_PARTY_SERVER',SERVER)).resolve()
    if not weights.is_file() or digest(weights)!=expected:raise ValueError(f'请核验 {title} 权重文件的路径与 SHA-256。')
    if not binary.is_file():raise ValueError('找不到本机 llama-server，请核对 THREE_PARTY_SERVER。')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    address=f'http://127.0.0.1:{port}'
    key=secrets.token_urlsafe(36)
    with tempfile.TemporaryDirectory(prefix='market-llm-') as td:
        auth=Path(td)/'local-key.txt';auth.write_text(key+'\n');auth.chmod(0o600)
        with (Path(td)/'runtime.log').open('w') as log:
            command=[str(binary),'-m',str(weights),'--host','127.0.0.1','--port',str(port),'--alias','local-market',
                 '--api-key-file',str(auth),'-np','1','-c','6144','--reasoning','off','--jinja',
                 '--chat-template-kwargs','{"enable_thinking":false}']
            proc=subprocess.Popen(command,stdout=log,stderr=log,stdin=subprocess.DEVNULL)
            try:
                for _ in range(180):
                    if proc.poll() is not None:raise RuntimeError('本地推理服务启动失败，请核对推理程序版本与可用内存。')
                    try:
                        req=urllib.request.Request(address+'/v1/models',headers={'Authorization':'Bearer '+key})
                        with HTTP.open(req,timeout=2) as f:
                            if json.load(f).get('data'):break
                    except (OSError,ValueError):pass
                    time.sleep(.25)
                else:raise RuntimeError('等待本地模型加载超时')
                yield LocalAgents(title,address,key)
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    try:proc.wait(timeout=15)
                    except subprocess.TimeoutExpired:proc.kill();proc.wait()
