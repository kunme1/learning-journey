"""本机角色推理。目录与协议校验只用标准库，首次请求才导入推理依赖。"""
from __future__ import annotations

from contextlib import ExitStack
from copy import deepcopy
from functools import lru_cache
import importlib.util
import json
import math
import os
from pathlib import Path
import sys
import threading
import time
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[2]
MODELS = {
    'q3': ('Qwen3-4B · Q4_K_M', ROOT/'.v3/Qwen3-4B-Q4_K_M.gguf'),
    'q05': ('Qwen2.5-0.5B-Instruct · Q4_K_M', ROOT/'.work/qwen.gguf'),
}
SERVER = ROOT/'.work/llama/llama-b13792/llama-server'


def _paths(key):
    return (Path(os.environ.get('V8_'+key.upper()+'_MODEL') or os.environ.get('V7_'+key.upper()+'_MODEL') or MODELS[key][1]).expanduser(),
            Path(os.environ.get('THREE_PARTY_SERVER') or SERVER).expanduser())


def catalog():
    """不检验权重摘要，不启动模型。完整性检查发生在首次加载时。"""
    missing = [k for k in ('langchain_core', 'langsmith', 'pydantic') if importlib.util.find_spec(k) is None]
    result = []
    for key, (name, _) in MODELS.items():
        path, binary = _paths(key)
        issues = []
        try:
            if not path.is_file() or not os.access(path, os.R_OK) or path.stat().st_size == 0:
                issues.append('本地权重缺失或不可读')
            if not binary.is_file() or not os.access(binary, os.X_OK):
                issues.append('本机 llama-server 缺失或不可执行')
        except OSError:
            issues.append('无法读取本地模型目录')
        if missing:
            issues.append('当前 Python 缺少依赖，请使用项目的 trace-env 环境')
        desc = '，'.join(issues) if issues else ('本地中文模型' if key=='q3' else '本地轻量模型')+'，首次使用时校验权重'
        result.append(dict(id=key, name=name, available=not issues, detail=desc))
    return result


def _require(ok, message):
    if not ok:
        raise InferenceError(message)


class InferenceError(RuntimeError):
    """可直接展示给用户的本机诊断信息。"""


def _lit(value):
    return json.dumps(value, ensure_ascii=False)


def _integer(low, high):
    """按十进制区间合并相邻前缀，避免为每个整数生成一个枚举选项。"""
    def span(a, b):
        if a == b:
            yield _lit(a)
            return
        n = len(a) - 1
        left, right = int(a[0]), int(b[0])
        if left == right:
            for tail in span(a[1:], b[1:]):
                yield _lit(a[0])+' '+tail
            return
        if a[1:] != '0'*n:
            for tail in span(a[1:], '9'*n):
                yield _lit(a[0])+' '+tail
            left += 1
        if b[1:] != '9'*n:
            for tail in span('0'*n, b[1:]):
                yield _lit(b[0])+' '+tail
            right -= 1
        if left <= right:
            head = _lit(str(left)) if left == right else f'[{left}-{right}]'
            yield head + ' [0-9]'*n

    def positive(a, b, prefix):
        while a <= b:
            end = min(b, 10**len(str(a))-1)
            for part in span(str(a), str(end)):
                yield prefix+part
            a = end+1
    parts = list(positive(max(0, low), high, ''))
    if low < 0:
        parts.extend(positive(max(1, -high), -low, '"-" '))
    return ' | '.join(parts)


def _name(x):
    return isinstance(x, str) and x.isprintable() and bool(x.strip())


def _rules(fields):
    _require(isinstance(fields, list) and fields, '缺少输出字段')
    seen = set()
    for f in fields:
        _require(isinstance(f, dict), '输出字段必须是对象')
        k, t = f.get('key'), f.get('type')
        _require(_name(k) and k not in seen, '输出字段名重复或为空')
        seen.add(k)
        if t == 'choice':
            opts = f.get('options')
            _require(isinstance(opts,list) and opts and all(map(_name,opts)) and len(set(opts))==len(opts),
                     '枚举字段需要互不重复的有效选项')
            yield k,t,opts,None
        elif t in ('text','int'):
            text = t=='text'
            lo, hi = f.get('min',1 if text else 0), f.get('max',32 if text else 1000)
            _require(type(lo) is int and type(hi) is int and lo <= hi, '字段上下限须为有序整数')
            if text:
                _require(1 <= lo <= hi <= 128, '短句长度范围为 1 到 128 个字符')
            else:
                _require(-2147483648 <= lo <= hi <= 2147483647, '整数须在有符号 32 位范围内')
            yield k,t,lo,hi
        else:
            raise InferenceError('不支持的字段类型')


def grammar(fields):
    """按字段顺序生成 GBNF，强制 JSON 结构、选项和整数边界。"""
    root, rules = [], []
    # 首字符排除空格，全部字符排除双引号、反斜杠、控制符和常见不可见分隔符。
    forbidden = r'"\\\x7F-\xA0\u1680\u2000-\u200F\u2028-\u202F\u2060-\u206F\u3000\uFEFF'
    initial, rest = (r'[^\x00-'+end+forbidden+']' for end in (r'\x20',r'\x1F'))
    for i,(key,kind,a,b) in enumerate(_rules(fields)):
        name = 'value'+str(i)
        root.extend([_lit((',' if i else '{')+_lit(key)+':'), name])
        if kind=='choice':
            rhs = ' | '.join(_lit(_lit(x)) for x in a)
        elif kind=='int':
            rhs = _integer(a,b)
        else:
            tail = '' if b==1 else ' '+rest+'{'+str(a-1)+','+str(b-1)+'}'
            rhs = _lit('"')+' '+initial+tail+' '+_lit('"')
        rules.append(name+' ::= '+rhs)
    return '\n'.join(['root ::= '+' '.join(root+[_lit('}')]), *rules, ''])


def decode(raw, fields):
    """离线复核模型原文，拒绝重复键、非整数、越界值及空白发言。"""
    specs = list(_rules(fields))
    def unique(pairs):
        values = dict(pairs)
        _require(len(values)==len(pairs), '模型输出含重复字段')
        return values
    try:
        result = json.loads(raw, object_pairs_hook=unique)
    except (TypeError, ValueError) as exc:
        raise InferenceError('模型输出不是有效 JSON') from exc
    _require(isinstance(result,dict) and list(result)==[s[0] for s in specs], '模型输出字段或顺序错误')
    for key,kind,a,b in specs:
        x = result[key]
        if kind=='choice':
            valid = x in a
        elif kind=='int':
            valid = type(x) is int and a <= x <= b
        else:
            valid = _name(x) and a <= len(x) <= b and not x[0].isspace() and not any(c in x for c in '"\\')
        _require(valid, f'字段“{key}”超出动作范围')
    return result


def _request(agent, task, seed):
    _require(isinstance(agent,dict) and _name(agent.get('id')) and _name(agent.get('name')), '角色标识或名称无效')
    _require(isinstance(agent.get('model'),str) and agent['model'] in MODELS, '请选择本地模型 q3 或 q05')
    _require(type(seed) is int and 0 <= seed < 4294967295, '随机种子须为有效非负整数')
    for k,lo,hi in [('temperature',0,1.5),('top_p',0.1,1)]:
        x = agent.get(k)
        _require(type(x) in (float,int) and lo<=x<=hi and math.isfinite(x), f'角色参数 {k} 超出范围')
    _require(isinstance(task,dict), '缺少推理任务')
    msgs,fields = task.get('messages'),task.get('fields')
    _require(isinstance(msgs,list) and msgs and all(isinstance(m,dict) and set(m)=={'role','content'}
             and m['role'] in ('system','user') and isinstance(m['content'],str) and m['content'].strip()
             for m in msgs) and msgs[-1]['role']=='user','请输入有效的系统和用户消息')
    g = grammar(fields)
    size = 8
    for key,kind,a,b in _rules(fields):
        size += len(_lit(key).encode()) + 2
        size += (max(len(_lit(o).encode()) for o in a) if kind=='choice' else
                 4*b+2 if kind=='text' else max(len(str(a)),len(str(b))))
    params = dict(temperature=agent['temperature'],top_p=agent['top_p'],max_tokens=max(96,size),
                  stream=False,cache_prompt=True,seed=seed,grammar=g)
    return deepcopy(msgs),params


@lru_cache(maxsize=1)
def _backend():
    # v4.backend 以顶层模块方式引用 market，仅在导入期间补充旧版目录。
    paths = [str(ROOT),str(ROOT/'v4')]
    sys.path[:0] = paths
    try:
        from v4 import backend
        from langsmith.run_helpers import tracing_context
        return backend, tracing_context
    finally:
        for p in paths:
            sys.path.remove(p)


def _capacity():
    try:
        memory = os.sysconf('SC_PHYS_PAGES')*os.sysconf('SC_PAGE_SIZE')
        return 2 if memory >= 12*1024**3 else 1
    except (ValueError, OSError, AttributeError):
        return 1


class Pool:
    """每个模型一个本地服务。请求串行执行，其他线程可关闭已启动的服务。"""
    def __init__(self, max_loaded=None):
        self.max_loaded = _capacity() if max_loaded is None else max_loaded
        _require(type(self.max_loaded) is int and self.max_loaded in (1,2), '驻留模型数只能为 1 或 2')
        self._active = {}
        self._serial = threading.Lock()
        self._lock = threading.Lock()
        self._closed = False

    def __enter__(self):
        return self

    def __exit__(self,*exc):
        self.close()

    def close(self):
        with self._lock:
            self._closed = True
            with ExitStack() as cleanup:
                for stack, _ in self._active.values():
                    cleanup.callback(stack.close)
                self._active.clear()

    def _drop(self,key):
        # 连接中断只释放对应服务。是否重新发出请求由调用者决定。
        with self._lock:
            failed = self._active.pop(key, None)
            if failed:
                failed[0].close()

    def _get(self,key):
        with self._lock:
            _require(not self._closed,'本地模型池已关闭')
            if key in self._active:
                return self._active[key][1]
            entry = next(c for c in catalog() if c['id']==key)
            _require(entry['available'],entry['detail'])
            backend,_ = _backend()
            if len(self._active)>=self.max_loaded:
                old,_ = self._active.pop(next(iter(self._active)))
                old.close()
            path,binary = _paths(key)
            with ExitStack() as stack:
                local = stack.enter_context(backend.service(key,model_path=path,exe=binary))
                # 复用旧版启动、摘要检查和受保护回环端点。每次请求复制无记忆的模型对象。
                template = next(iter(local.roles.values()))
                self._active[key] = (stack.pop_all(),template)
            return template

    def ask(self,agent,task,seed):
        with self._serial:
            try:
                messages,params = _request(agent,task,seed)
                prompt,prototype = self._get(agent['model'])
                backend,no_cloud = _backend()
                chat = prototype.model_copy(update={'actor':agent['id']})
                with no_cloud(enabled=False):
                    trace = backend.RunTree(name=agent['name']+'·角色决策',run_type='chain',
                          inputs={'actor':agent['id']},project_name='trade-workbench-offline')
                    child = trace.create_child(name=chat.model_name,run_type='llm',
                          inputs={'messages':messages,'parameters':params})
                    started = time.perf_counter()
                    response = (prompt|chat.bind(**params)).invoke({'dialog':messages},
                               config={'run_name':agent['name']+'·本机推理'})
                    ms = round((time.perf_counter()-started)*1000,2)
                    raw,tokens = response.content,response.usage_metadata
                    finish = response.response_metadata.get('finish')
                    _require(finish=='stop','模型响应被截断或未正常结束')
                    _require(isinstance(tokens,dict) and
                             all(type(tokens.get(k)) is int and tokens[k]>0
                                 for k in ('input_tokens','output_tokens','total_tokens')) and
                             tokens['total_tokens']==tokens['input_tokens']+tokens['output_tokens'],
                             '本机模型缺少有效词元记录')
                    _require(isinstance(raw,str),'本机模型没有返回文本')
                    decode(raw,task['fields'])
                    child.end(outputs={'raw':raw,'usage':tokens})
                    trace.end(outputs={'raw':raw})
                return dict(raw=raw,actor=agent['id'],model=chat.model_name,model_id=agent['model'],
                            seed=seed,ms=ms,tokens=dict(tokens),run=str(child.id),trace=str(trace.trace_id),
                            messages=messages,params=params,finish=finish,error=None,
                            start=child.start_time.isoformat(),end=child.end_time.isoformat())
            except InferenceError:
                raise
            except HTTPError as exc:
                raise RuntimeError(f'本机模型请求失败，HTTP {exc.code}，请检查输入长度与动作约束。') from exc
            except (URLError,TimeoutError,ConnectionError) as exc:
                self._drop(agent['model'])
                raise RuntimeError('本机模型服务连接中断，本次未执行任何动作。') from exc
            except ValueError as exc:
                raise RuntimeError('本机模型校验失败，请检查权重和请求参数。') from exc
            except Exception as exc:
                raise RuntimeError('本机推理失败，请确认依赖、内存和启动权限。'+type(exc).__name__) from exc
