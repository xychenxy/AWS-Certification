import fitz,re,json,pathlib
root=pathlib.Path(__file__).resolve().parents[1];doc=fitz.open(root/'AIF-C01 585题(1).pdf');out=root/'practice-exam/dist';(out/'images/zh').mkdir(exist_ok=True)
lines=[]
for pi,page in enumerate(doc):
 for b in page.get_text('dict')['blocks']:
  for l in b.get('lines',[]):
   t=''.join(s['text'] for s in l['spans']).strip()
   t=re.sub(r'^\. ([A-F]) ',r'\1. ',t)
   if t=='有助于降低模型的复杂度':t='A. '+t
   if t and not ('店铺' in t or 'shop63989109' in t):lines.append((pi,l['bbox'][1],l['bbox'][3],t))
starts=[i for i,l in enumerate(lines) if re.fullmatch(r'问题\s*\d+',l[3])]
assert len(starts)==585
english=json.loads((out/'questions.json').read_text())
def clean(ls):
 s='\n'.join(l[3] for l in ls)
 return re.sub(r'\n',' ',s).strip()
def crops(start,end,name):
 a,ay=start;b,by=end;result=[]
 for p in range(a,b+1):
  page=doc[p];top=ay if p==a else 28;bottom=by if p==b else page.rect.height-35
  if bottom-top<8:continue
  path=f'images/zh/{name}-{p+1}.png';page.get_pixmap(matrix=fitz.Matrix(1.6,1.6),clip=fitz.Rect(25,max(0,top),page.rect.width-25,min(page.rect.height,bottom))).save(out/path);result.append(path)
 return result
qs=[]
for n,si in enumerate(starts):
 ls=lines[si:starts[n+1] if n+1<len(starts) else len(lines)];id=n+1;e=english[n]
 ai=next((i for i,l in enumerate(ls) if re.match(r'^正确答案\s*[：:]',l[3])),None)
 split={143:(56,498),185:(73,460),245:(97,287),481:(201,535),506:(214,300)}.get(id)
 if ai is None:
  assert split,id
  ai=next(i for i,l in enumerate(ls) if re.match(r'^(部分|章节)\s*[：:]',l[3]))
  ls.insert(ai,(split[0],split[1],split[1],'正确答案：'))
 # Repair omitted option letters in the source OCR.
 if e['type']=='choice':
  keys=[l[3][0] for l in ls[1:ai] if re.match(r'^[A-F][.．]',l[3])]
  if 'A' not in keys:
   bi=next(i for i,l in enumerate(ls[:ai]) if l[3].startswith('B.'))
   p,y,z,t=ls[bi-1];ls[bi-1]=(p,y,z,'A. '+t)
  if id==507:
   p,y,z,t=ls[ai-1];ls[ai-1]=(p,y,z,'D. '+t)
 ans=re.split('[：:]',ls[ai][3],maxsplit=1)[1].strip()
 oi=[i for i in range(1,ai) if re.match(r'^[A-F][.．]\s*',ls[i][3])]
 ex=next((i for i in range(ai+1,len(ls)) if re.search(r'解释\s*[：:]',ls[i][3])),None)
 q={'id':id,'type':e['type'],'prompt':clean(ls[1:oi[0] if oi else ai]),'options':[],'answer':e['answer'],'page':ls[0][0]+1,'explanation':(re.split(r'解释\s*[：:]',ls[ex][3],maxsplit=1)[-1]+' '+clean(ls[ex+1:])).strip() if ex is not None else ''}
 for k,i in enumerate(oi):q['options'].append({'key':ls[i][3][0],'text':re.sub(r'^[A-F][.．]\s*','',clean(ls[i:oi[k+1] if k+1<len(oi) else ai]))})
 if e['type']=='choice':
  assert list(ans)==e['answer'],(id,ans,e['answer'])
  assert [o['key'] for o in q['options']]==[o['key'] for o in e['options']],id
 else:
  q['questionImages']=crops((ls[0][0],ls[0][1]),(ls[ai][0],ls[ai][1]),f'q{id}')
  end=next((l for l in ls[ai+1:] if re.match(r'^(部分|章节)\s*[：:]',l[3])),ls[-1])
  q['answerImages']=crops((ls[ai][0],ls[ai][2]),(end[0],end[1]),f'a{id}')
 qs.append(q)
assert len(qs)==585,len(qs)
(out/'questions.zh.json').write_text(json.dumps(qs,ensure_ascii=False,indent=2));print('Imported and aligned 585 Chinese questions')
