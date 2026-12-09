import fitz,re,json,pathlib
root=pathlib.Path(__file__).resolve().parents[1]
doc=fitz.open(root/'AIF-C01 585题 英文(1).pdf')
out=root/'practice-exam/dist'; (out/'images').mkdir(parents=True,exist_ok=True)
lines=[]
for pi,page in enumerate(doc):
 for b in page.get_text('dict')['blocks']:
  for l in b.get('lines',[]):
   t=''.join(s['text'] for s in l['spans']).strip()
   if t and not ('店铺' in t or 'shop63989109' in t):lines.append((pi,l['bbox'][1],l['bbox'][3],t))
# The PDF stores the Q453 heading out of reading order; restore its position.
heading=next(l for l in lines if l[3]=='QUESTION 453')
lines.remove(heading)
position=next(i for i,l in enumerate(lines) if l[3].startswith('A company needs to scan its Amazon EC2'))
lines.insert(position,heading)
starts=[i for i,l in enumerate(lines) if re.fullmatch(r'QUESTION \d+',l[3])]
def clean(ls):return re.sub(r'\s+',' ',' '.join(l[3] for l in ls)).strip()
def crops(start,end,name):
 a,ay=start; b,by=end; result=[]
 for p in range(a,b+1):
  page=doc[p]; top=ay if p==a else 28; bottom=by if p==b else page.rect.height-35
  if bottom-top<8:continue
  path=f'images/{name}-{p+1}.png';page.get_pixmap(matrix=fitz.Matrix(1.6,1.6),clip=fitz.Rect(25,max(0,top),page.rect.width-25,min(page.rect.height,bottom))).save(out/path)
  result.append(path)
 return result
qs=[]
for n,si in enumerate(starts):
 ls=lines[si:starts[n+1] if n+1<len(starts) else len(lines)];id=int(ls[0][3].split()[1]); ai=next((i for i,l in enumerate(ls) if l[3].startswith('Correct Answer:')),None)
 if ai is None: print('MISSING',id,ls);continue
 ans=ls[ai][3].split(':',1)[1].strip(); oi=[i for i in range(1,ai) if re.match(r'^[A-F]\. ',ls[i][3])]
 ex=next((i for i in range(ai+1,len(ls)) if ls[i][3]=='Explanation:'),None)
 q={'id':id,'prompt':clean(ls[1:oi[0] if oi else ai]).replace('HOTSPOT ','').replace('Hot Area:','').strip(),'options':[], 'answer':list(ans) if re.fullmatch('[A-F]+',ans) else [], 'explanation':clean(ls[ex+1:]) if ex is not None else '', 'page':ls[0][0]+1}
 for k,i in enumerate(oi):q['options'].append({'key':ls[i][3][0],'text':clean(ls[i:(oi[k+1] if k+1<len(oi) else ai)])[3:]})
 q['type']='choice' if q['answer'] and oi else 'visual'
 if q['type']=='visual':
  q['questionImages']=crops((ls[0][0],ls[0][1]),(ls[ai][0],ls[ai][1]),f'q{id}')
  end=next((l for l in ls[ai+1:] if l[3].startswith('Section:')),ls[-1])
  q['answerImages']=crops((ls[ai][0],ls[ai][2]),(end[0],end[1]),f'a{id}')
 qs.append(q)
assert len(qs)==585 and [q['id'] for q in qs]==list(range(1,586))
for q in qs:
 if q['type']=='choice':assert set(q['answer'])<=set(o['key'] for o in q['options']),q['id']
(out/'questions.json').write_text(json.dumps(qs,ensure_ascii=False,indent=2))
print(json.dumps({'total':len(qs),'choice':sum(q['type']=='choice' for q in qs),'visual':sum(q['type']=='visual' for q in qs),'multiple':sum(len(q['answer'])>1 for q in qs)}))
