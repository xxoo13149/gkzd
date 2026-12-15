#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Append local IMA trace JSON to the existing V8 single-file page.
Python 3 standard library only; never launches browsers or deploys/commits/pushes.
"""
import argparse, ast, datetime as dt, hashlib, json, math, re, sys, urllib.request
from pathlib import Path
SRC=Path(__file__).resolve().parent; ROOT=SRC.parent
HOME=ROOT/'index.html'; TRACES=SRC/'traces.js'; CONFIG=SRC/'config.js'
NEWLINE='\r\n' if b'\r\n' in HOME.read_bytes() else '\n'
PAGES_URL='https://xxoo13149.github.io/gkzd/'
FIELDS=('id','date','topic','kind','type','title','body','note','minutes','questions','score','src','by')
MARKER='window.GK_TRACES = ['
class SyncError(Exception): pass
def fail(msg): raise SyncError(msg)
def read_text(path): return path.read_bytes().decode('utf-8-sig')
def source_traces(text):
    if text.count(MARKER)!=1: fail('traces.js marker missing or ambiguous')
    start=text.index(MARKER)+len(MARKER)-1; depth=0; quote=None; escaped=False; i=start
    while i<len(text):
        c=text[i]
        if quote:
            if escaped: escaped=False
            elif c=='\\': escaped=True
            elif c==quote: quote=None
        elif c in ('"',"'"): quote=c
        elif c=='[': depth+=1
        elif c==']':
            depth-=1
            if depth==0:
                raw=text[start:i+1]; chunks=[]; pos=0; q=None; esc=False
                while pos<len(raw):
                    c=raw[pos]
                    if q:
                        if esc: chunks.append(c); esc=False; pos+=1; continue
                        if c=='\\': chunks.append(c); esc=True; pos+=1; continue
                        if c==q: chunks.append('"' if q=="'" else c); q=None
                        elif q=="'" and c=='"': chunks.append('\\"')
                        else: chunks.append(c)
                        pos+=1; continue
                    if c in ('"',"'"): q=c; chunks.append('"' if c=="'" else c); pos+=1; continue
                    if c.isalpha() or c in '_$':
                        end=pos+1
                        while end<len(raw) and (raw[end].isalnum() or raw[end] in '_$'): end+=1
                        token=raw[pos:end]; look=end
                        while look<len(raw) and raw[look].isspace(): look+=1
                        chunks.append(json.dumps(token) if look<len(raw) and raw[look]==':' else token); pos=end; continue
                    chunks.append(c); pos+=1
                js=''.join(chunks); js=re.sub(r',\s*([}\]])',r'\1',js)
                js=re.sub(r'(?<![\w"\'])null(?![\w"\'])','None',js); js=re.sub(r'(?<![\w"\'])true(?![\w"\'])','True',js); js=re.sub(r'(?<![\w"\'])false(?![\w"\'])','False',js)
                try: value=ast.literal_eval(js)
                except Exception as e: fail('cannot parse traces.js literal safely: '+str(e))
                if not isinstance(value,list) or not all(isinstance(x,dict) for x in value): fail('traces.js must be array of objects')
                return value
        i+=1
    fail('unterminated traces.js array')
def slot_match(html,name):
    pat=re.compile(r'(<script\b(?=[^>]*\bid=["\']'+re.escape(name)+r'["\'])[^>]*>)(.*?)(</script\s*>)',re.I|re.S); found=list(pat.finditer(html))
    if len(found)!=1: fail(f'expected exactly one script#{name}, got {len(found)}')
    return found[0]
def read_slots(html):
    out={}
    for name in ('trace-data','course-data'):
        m=slot_match(html,name)
        try: out[name]=json.loads(m.group(2))
        except Exception as e: fail(f'invalid script#{name} JSON: {e}')
    if not isinstance(out['trace-data'],list): fail('trace-data must be array')
    c=out['course-data']
    if isinstance(c,dict):
        if not isinstance(c.get('courses'),list): fail('course-data.courses must be array')
    elif not isinstance(c,list): fail('course-data must be array or object')
    return out
def replace_slot(html,name,value):
    m=slot_match(html,name); data=json.dumps(value,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    return html[:m.start(2)]+data+html[m.end(2):]
def canonical(x): return {k:x.get(k) for k in FIELDS}
def date_ok(x):
    try:return isinstance(x,str) and len(x)==10 and dt.date.fromisoformat(x).isoformat()==x
    except ValueError:return False
def validate(x,n):
    if not isinstance(x,dict):fail(f'record {n}: expected object')
    required=('id','date','topic','kind','type','title','body','src','by')
    if any(k not in x for k in required):fail(f'record {n}: missing field')
    if not date_ok(x['date']):fail(f'record {n}: invalid ISO date')
    if not isinstance(x['id'],str) or not re.fullmatch(r'ima-\d{4}-\d{2}-\d{2}-[A-Za-z0-9_-]{4,64}',x['id']) or not x['id'].startswith('ima-'+x['date']+'-'):fail('id must be ima-YYYY-MM-DD-<stable 4-64 char suffix>')
    for k in ('topic','kind','type','title','body','src','by'):
        if not isinstance(x[k],str) or not x[k].strip():fail(f'record {n}: {k} must be nonempty string')
    for k in ('note','minutes','questions','score'):x.setdefault(k,None)
    if x['note'] is not None and not isinstance(x['note'],str):fail('note must be string or null')
    for k in ('minutes','questions','score'):
        v=x[k]
        if v is not None and (isinstance(v,bool) or not isinstance(v,(int,float)) or v<0 or not math.isfinite(v)):fail(f'{k} must be nonnegative number or null')
    return {k:x.get(k) for k in FIELDS}
def lesson(x):
    title=x['title']; board=x['topic'].strip()
    if re.search(r'限时真题|模考|套卷|整卷|复盘|诊断基线',title) or x.get('kind') in ('专项练习','限时真题','模考','复盘'):return None
    kind='综合刷题' if '综合刷题' in title else '精讲' if ('精讲' in title or '讲义' in title) else '精练' if '精练' in title else None
    if not kind:return None
    m=re.search(r'(?:综合刷题|精讲|精练|讲义|讲|课)\s*第?\s*([一二三四五六七八九十]|\d+)',title); seq=m.group(1) if m else re.sub(r'[\s\W_]+','',title)[:20]
    return board,board+'|'+kind+'|'+seq
def course_rows(text):
    return [{'name':n,'total':int(t),'done':int(d)} for n,t,d in re.findall(r"\{\s*name:\s*['\"]([^'\"]+)['\"]\s*,\s*total:\s*(\d+)\s*,\s*done:\s*(\d+)",text)]
def update_config(text,records):
    m=re.search(r'countedLessons:\s*\[([^\]]*)\]',text)
    if not m:fail('config.js missing countedLessons')
    seen=set(re.findall(r"'([^']+)'",m.group(1))); bumps=[]
    for x in records:
        item=lesson(x)
        if item and item[1] not in seen:seen.add(item[1]);bumps.append(item)
    if not bumps:return text,[]
    repl='countedLessons: ['+','.join("'"+k.replace("'","\\'")+"'" for k in sorted(seen))+']'; text=text[:m.start()]+repl+text[m.end():]
    from collections import Counter
    rows=course_rows(text)
    for board,num in Counter(b for b,_ in bumps).items():
        found=[x for x in rows if x['name']==board]
        if len(found)!=1:fail(f'course board missing or ambiguous: {board}')
        if found[0]['done']+num>found[0]['total']:fail('course increment exceeds configured total: '+board)
        pat=re.compile(r"(\{ name: ['\"]"+re.escape(board)+r"['\"][^}]*?done:\s*)(\d+)",re.S); ms=list(pat.finditer(text))
        if len(ms)!=1:fail(f'course board missing or ambiguous: {board}')
        row=ms[0]; text=text[:row.start(2)]+str(found[0]['done']+num)+text[row.end(2):]
    return text,[k for _,k in bumps]
def check():
    html=read_text(HOME); slots=read_slots(html); records=source_traces(read_text(TRACES)); ids=[x.get('id') for x in records]
    for n,x in enumerate(records,1):
        if not isinstance(x.get('id'),str) or not x.get('id') or not date_ok(x.get('date')): fail(f'invalid historical record identity/date at {n}')
    if len(ids)!=len(set(ids)):fail('duplicate record IDs')
    if [canonical(x) for x in records]!=[canonical(x) for x in slots['trace-data']]:fail('homepage traces differ from source')
    rows=course_rows(CONFIG.read_text(encoding='utf-8')); embedded=slots['course-data']; embedded=embedded.get('courses') if isinstance(embedded,dict) else embedded
    if not rows or [{k:x.get(k) for k in ('name','total','done')} for x in embedded]!=rows:fail('homepage course slot differs from config')
    print(json.dumps({'ok':True,'traces':len(records),'days':len({x.get('date') for x in records}),'courses':len(rows),'slots':'unique and consistent'},ensure_ascii=False))
def add(path,dry):
    incoming=json.loads(Path(path).read_text(encoding='utf-8-sig'))
    if not isinstance(incoming,list):fail('input must be JSON array')
    text=read_text(TRACES); old=source_traces(text); ids={x.get('id'):x for x in old}; batch={}; fresh=[]
    for n,item in enumerate(incoming,1):
        x=validate(dict(item) if isinstance(item,dict) else item,n); ident=x['id']
        if ident in batch:
            if canonical(batch[ident])!=x:fail('conflicting input ID: '+ident)
            continue
        batch[ident]=x
        if ident in ids:
            if canonical(ids[ident])!=x:fail('ID conflicts with history: '+ident)
        else:fresh.append(x)
    if not fresh:print(json.dumps({'ok':True,'added':0,'changed':False},ensure_ascii=False));return
    days={}
    for x in old:days.setdefault(x.get('date'),[]).append(x)
    # 幂等以「同日 + 正文 + 来源」为准，不比较 title：历史记录的 title 与
    # 知识库标题口径可能不同，若把 title 纳入条件，同一条已同步记录会被
    # 误判为新增而重复写入。批次内部同样应用该拦截。
    norm=lambda s:(s or '').strip() if isinstance(s,str) else s
    for x in fresh:
        if any(norm(y.get('body'))==norm(x['body']) and norm(y.get('src'))==norm(x['src']) for y in days.get(x['date'],[])):fail('same-day likely duplicate content: '+x['id'])
        days.setdefault(x['date'],[]).append(x)
    fresh.sort(key=lambda x:(x['date'],x['id']),reverse=True); pos=text.index(MARKER)+len(MARKER)
    new_text=text[:pos]+NEWLINE+''.join('  '+json.dumps(x,ensure_ascii=False,separators=(',',':'))+','+NEWLINE for x in fresh)+text[pos:]
    cfg=read_text(CONFIG); new_cfg,keys=update_config(cfg,fresh); html=read_text(HOME); slots=read_slots(html)
    if [canonical(x) for x in slots['trace-data']]!=[canonical(x) for x in old]:fail('homepage trace data drift')
    new_html=replace_slot(html,'trace-data',[*fresh,*slots['trace-data']])
    if keys:
        course=slots['course-data']; rows=course_rows(new_cfg); course={**course,'courses':rows} if isinstance(course,dict) else rows; new_html=replace_slot(new_html,'course-data',course)
    if dry:print(json.dumps({'ok':True,'added':len(fresh),'ids':[x['id'] for x in fresh],'course_keys_added':keys,'dry_run':True},ensure_ascii=False));return
    if source_traces(new_text)[len(fresh):]!=old:fail('history changed while staging')
    expected=replace_slot(html,'trace-data',[*fresh,*slots['trace-data']])
    if keys:
        course=slots['course-data']; rows=course_rows(new_cfg); course={**course,'courses':rows} if isinstance(course,dict) else rows; expected=replace_slot(expected,'course-data',course)
    if expected!=new_html:fail('homepage differs outside data slots')
    old_outside=html; new_outside=new_html
    for slot_name in ('trace-data','course-data'):
        old_match=slot_match(old_outside,slot_name); new_match=slot_match(new_outside,slot_name)
        old_outside=old_outside[:old_match.start(2)]+'<DATA>'+old_outside[old_match.end(2):]
        new_outside=new_outside[:new_match.start(2)]+'<DATA>'+new_outside[new_match.end(2):]
    if old_outside!=new_outside:fail('homepage non-data bytes changed')
    HOME.write_bytes(new_html.encode('utf-8')); TRACES.write_bytes(new_text.encode('utf-8'))
    if cfg!=new_cfg:CONFIG.write_bytes(new_cfg.encode('utf-8'))
    print(json.dumps({'ok':True,'added':len(fresh),'ids':[x['id'] for x in fresh],'course_keys_added':keys,'dry_run':False},ensure_ascii=False))
def verify_pages():
    req=urllib.request.Request(PAGES_URL,headers={'User-Agent':'gkzd-sync-readonly/1','Cache-Control':'no-cache'})
    with urllib.request.urlopen(req,timeout=30) as r:data=r.read(); status=r.status
    local=HOME.read_bytes(); same=local==data; print(json.dumps({'ok':status==200 and same,'status':status,'url':PAGES_URL,'local_sha256':hashlib.sha256(local).hexdigest(),'pages_sha256':hashlib.sha256(data).hexdigest(),'byte_match':same,'pages_bytes':len(data)},ensure_ascii=False))
    if status!=200 or not same:fail('Pages differs from root index.html')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');p.add_argument('--verify-pages',action='store_true');p.add_argument('--add',metavar='JSON');p.add_argument('--dry-run',action='store_true');a=p.parse_args()
    if a.dry_run and not a.add:p.error('--dry-run requires --add')
    if sum((a.check,a.verify_pages,bool(a.add)))!=1:p.error('choose exactly one operation')
    try: check() if a.check else verify_pages() if a.verify_pages else add(a.add,a.dry_run)
    except Exception as e:print(json.dumps({'ok':False,'error':str(e)},ensure_ascii=False),file=sys.stderr);return 1
    return 0
if __name__=='__main__':sys.exit(main())
