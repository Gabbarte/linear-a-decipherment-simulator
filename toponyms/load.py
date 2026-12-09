import json,re
def loadmap(path):
    s=open(path,encoding='utf8').read()
    a=s.index('new Map(')+len('new Map(')
    m=re.compile(r'\n\]\s*\);').search(s,a)
    body=s[a:m.start()+2].strip()
    body=re.sub(r'\\u\{([0-9a-fA-F]+)\}',lambda m:chr(int(m.group(1),16)),body)
    body=re.sub(r',\s*([\]}])',r'\1',body)
    return json.loads(body,strict=False)
