from pathlib import Path
import base64
P=Path(__file__).resolve().parent;root=P.parent
b64=lambda p:base64.b64encode(p.read_bytes()).decode('ascii')
css=(P/'desktop.css').read_text()+'\n'+(P/'site.css').read_text()
css=css.replace('@@WALL@@','data:image/jpeg;base64,'+b64(P/'hillside.jpg'))
js='\n'.join((P/(n+'.js')).read_text() for n in ['icons','avatars','system','music','messenger','browser','init'])
html=(P/'shell.html').read_text().replace('@@CSS@@',css).replace('@@CATS@@','data:image/svg+xml;base64,'+b64(root/'Peach-and-Goma.svg')).replace('@@JS@@',js)
(root/'versions').mkdir(exist_ok=True)
(root/'versions/from-memory.html').write_text(html)
print('Assembled standalone desktop:',len(html.encode('utf8')),'bytes')
