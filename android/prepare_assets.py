import json,sys,pathlib,os,xml.etree.ElementTree as ET
out=pathlib.Path(sys.argv[1])
root=pathlib.Path(__file__).resolve().parents[1]
fields=['native','language','sample','capital','currency','cities','industry','exports','imports']
config={'version':'0.18.0','levels':{'1':['capital'],'2':['native','language','sample','capital','currency'],'3':fields},'fields':fields}
(out/'config.json').write_text(json.dumps(config,ensure_ascii=False))
s=(root/'public/index.html').read_text()
s=s.replace('<link rel="manifest" href="manifest.webmanifest">','').replace('نسخه Web <bdi id="version">0.18.0</bdi>','Android <bdi id="version">1.14.0</bdi> · Game 0.18.0')
start=s.index('<a href="admin.html">')
end=s.index('</footer>',start)
s=s[:start]+'<a href="https://flags.masirad.ir" target="_self">وب‌سایت Flags</a><span>نسخه مستقل آفلاین</span>'+s[end:]
s=s.replace('src="shell.js"','src="shell-android.js"')
# WebView has no Blob-download bridge; keep paint state but hide browser-only export.
s=s.replace('id="atlas-paint-export"','id="atlas-paint-export" hidden')
(out/'index.html').write_text(s)
shell=(root/'public/shell.js').read_text().split(';let installPrompt;')[0]+';'
(out/'shell-android.js').write_text(shell)
p=out/'game.js';p.write_text(p.read_text().replace("a.target='_blank'","a.target='_self'"))

manifest=ET.parse(root/'android/AndroidManifest.xml').getroot()
ns='{http://schemas.android.com/apk/res/android}'
meta={'web':(root/'VERSION').read_text().strip(),'android':manifest.attrib[ns+'versionName'],'build':int(manifest.attrib[ns+'versionCode']),'commit':os.environ.get('FLAGS_SOURCE_COMMIT','unknown'),'branch':os.environ.get('FLAGS_SOURCE_BRANCH','unknown')}
(out/'build-info.json').write_text(json.dumps(meta))
