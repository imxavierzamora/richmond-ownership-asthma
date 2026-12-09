import json,sys
t=open('page_template.html',encoding='utf-8').read()
d=open('data.json',encoding='utf-8').read().replace('</','<\\/')
assert t.count('/*DATA*/null')==1
open(sys.argv[1],'w',encoding='utf-8').write(t.replace('/*DATA*/null',d))
