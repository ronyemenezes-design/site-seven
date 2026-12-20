"""Otimizações de carregamento aplicadas ao index.html (rodar uma vez; idempotente)."""
import re
p='index.html'; s=open(p,encoding='utf-8').read(); n0=len(s)
def tira_script(pat):
    global s
    s,n=re.subn(r'<script[^>]*src=["\'][^"\']*'+pat+r'[^"\']*["\'][^>]*></script>\s*','',s); return n
def tira_css(pat):
    global s
    s,n=re.subn(r'<link rel=\'stylesheet\'[^>]*href=\'[^\']*'+pat+r'[^\']*\'[^>]*/?>\s*','',s); return n
rem={}
for pat in ['cdn-reach.hostinger.com','vendor/react.min.js','vendor/react-dom.min.js','react-jsx-runtime','escape-html.min.js','dist/element.min.js',
            'metform/assets/libs/htm','metform/build/frontend','cute-alert/cute-alert.js','font-awesome/js/v4-shims']:
    rem[pat]=tira_script(pat)
for pat in ['hostinger-reach','cute-alert/style.css','text-editor/text-editor.css','font-awesome/css/all.min.css','font-awesome/css/v4-shims',
            'font-awesome/css/brands.css','font-awesome/css/fontawesome.css','font-awesome/css/solid.css','fonts.googleapis.com']:
    rem[pat]=tira_css(pat)
# scripts inline de configuração do metform / emoji do WordPress
s,n=re.subn(r'<script[^>]*id=["\']wp-emoji-settings["\'][^>]*>.*?</script>\s*','',s,flags=re.S); rem['emoji-settings']=n
s,n=re.subn(r'<script(?![^>]*src)[^>]*>\s*window\._wpemojiSettings.*?</script>\s*','',s,flags=re.S); rem['emoji']=n
s,n=re.subn(r'<script[^>]*id=["\'](?:metform|mf|htm|cute-alert)[^"\']*-js-(?:extra|before|after)["\'][^>]*>.*?</script>\s*','',s,flags=re.S); rem['metform-inline']=n
# fontes: uma requisição só, apenas os pesos usados
fonts=('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
 '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;600;700&family=Roboto+Slab:wght@400&family=Poppins:wght@400;500;600;700&family=Inter+Tight:wght@400;500;600;700&display=swap">\n')
if 'css2?family=Roboto' not in s: s=s.replace('</head>',fonts+'</head>',1)
# imagens fora do topo: carregamento sob demanda
def lazy(m):
    tag=m.group(0)
    if 'loading=' in tag or 'logo-seven' in tag: return tag
    return tag.replace('<img ','<img loading="lazy" decoding="async" ',1)
s=re.sub(r'<img [^>]*>',lazy,s)
open(p,'w',encoding='utf-8').write(s)
print(rem, n0, '->', len(s))
