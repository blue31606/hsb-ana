import re
def clean(c):
    c=re.sub(r'\[((?:[^\[\]]|\[[^\]]*\])*)\]\([^)]*\)',r'\1',c)
    c=c.replace('`','').replace('<br/>','\n').replace('**','').strip()
    return c
def tables(path):
    L=open(path).read().split('\n'); ctx=['','','','']; out=[]; i=0
    while i<len(L):
        m=re.match(r'^(#{1,4}) (.*)',L[i])
        if m: ctx[len(m.group(1))-1]=clean(m.group(2)); ctx[len(m.group(1)):]=['']*(4-len(m.group(1)))
        if L[i].startswith('|') and i+1<len(L) and re.match(r'^\|[-:| ]+\|$',L[i+1]):
            hdr=[clean(x) for x in L[i].strip('|').split('|')]; rows=[]; i+=2
            while i<len(L) and L[i].startswith('|'):
                rows.append([clean(x) for x in re.split(r'(?<!\\)\|',L[i].strip()[1:-1])]); i+=1
            out.append((tuple(ctx),hdr,rows)); continue
        i+=1
    return out
if __name__=='__main__':
    for ctx,h,r in tables('regmap.md'): print(ctx[1:],h,len(r))
    for ctx,h,r in tables('registers.md'): print('R',ctx[1:],h,len(r))
