import json,sys,pathlib
out=pathlib.Path(sys.argv[1])
root=pathlib.Path(__file__).resolve().parents[1]
fields=['native','language','sample','capital','currency','cities','industry','exports','imports']
config={'version':'0.3.2','levels':{'1':['capital'],'2':['native','language','sample','capital','currency'],'3':fields},'fields':fields}
(out/'config.json').write_text(json.dumps(config,ensure_ascii=False))
s=(root/'public/index.html').read_text()
s=s.replace('<link rel="manifest" href="manifest.webmanifest">','').replace('نسخه Web <bdi id="version">0.3.2</bdi>','Android <bdi id="version">1.0.0</bdi> · Game 0.3.2')
start=s.index('<a href="admin.html">')
end=s.index('</footer>',start)
s=s[:start]+'<a href="https://masirad.ir" target="_self">وب‌سایت Flags</a><span>نسخه مستقل آفلاین</span>'+s[end:]
s=s.replace('src="shell.js"','src="shell-android.js"')
(out/'index.html').write_text(s)
shell=(root/'public/shell.js').read_text().split(';let installPrompt;')[0]+';'
(out/'shell-android.js').write_text(shell)
p=out/'game.js';p.write_text(p.read_text().replace("a.target='_blank'","a.target='_self'"))
