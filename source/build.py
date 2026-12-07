from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
p=Path(__file__).resolve().parent
s=(p/'boilerplate.html').read_text(encoding='utf-8')
for key,filename in [('/* INLINE_CSS */','styles.css'),('/* INLINE_DATA */','content.js'),('/* INLINE_DEPTH */','lesson-depth.js'),('/* INLINE_PERSONAL */','personal.js'),('/* INLINE_JS */','app.js')]:
    content=(p/filename).read_text(encoding='utf-8')
    if filename=='styles.css': content+='\n'+(p/'premium.css').read_text(encoding='utf-8')+'\n'+(p/'learning.css').read_text(encoding='utf-8')+'\n'+(p/'art-motion.css').read_text(encoding='utf-8')+'\n'+(p/'titanium2.css').read_text(encoding='utf-8')
    if filename=='lesson-depth.js': content+='\nconst CURRICULUM4 = '+(p/'curriculum4.json').read_text(encoding='utf-8')+';\n'+(p/'learning4.js').read_text(encoding='utf-8')
    if filename=='app.js': content=(p/'art-motion.js').read_text(encoding='utf-8')+'\n'+(p/'titanium-ui.js').read_text(encoding='utf-8')+'\n'+(p/'telegram-gestures.js').read_text(encoding='utf-8')+'\n'+content
    if filename=='app.js': content=content.replace('function lessonPage()', (p/'learning-ui.js').read_text(encoding='utf-8')+'\nfunction lessonPage()')
    s=s.replace(key,content)
(p/'index.html').write_text(s,encoding='utf-8')
labs=p.parent/'labs'
if labs.exists():
    with ZipFile(p/'assets/academy-labs-v4.zip','w',ZIP_DEFLATED) as archive:
        for f in sorted(labs.rglob('*')):
            if not f.is_file() or any(part in {'node_modules','.next','.data'} for part in f.relative_to(labs).parts):
                continue
            if f.name.startswith('.env') or f.name=='.DS_Store' or f.suffix in {'.tsbuildinfo','.log'}:
                continue
            archive.write(f,f.relative_to(p.parent))
print('Generated',p/'index.html')
