"""Gera páginas internas com o cabeçalho, o topo animado e o rodapé da página inicial.
Rodar de novo sempre que o cabeçalho/rodapé do site mudar:  python3 tools/gerar-paginas.py"""
import re, os
def gerar(conteudo,saida,R,selo,titulo,texto,titulo_aba,descricao):
    home=open('index.html',encoding='utf-8').read()
    home=open('index.html',encoding='utf-8').read()
    tool=open(conteudo,encoding='utf-8').read()

    # --- partes da ferramenta
    css=re.search(r'<style>(.*?)</style>',tool,re.S).group(1)
    main=re.search(r'<main class="wrap">(.*?)</main>',tool,re.S).group(1)
    script=re.findall(r'<script>(.*?)</script>',tool,re.S)[-1]
    # remove estilos de página inteira (cabeçalho/topo/rodapé/body) do CSS da ferramenta
    css=re.sub(r'\nbody\{[^}]*\}','\n',css)
    for sel in ['header','header .wrap','header img','header nav','header nav a','header nav a:hover,header nav a.ativo',
                '.hero','.selo','.hero h1','.hero p','footer','footer .wrap','footer a']:
        css=css.replace('\n'+sel+'{', '\n.x-removido '+sel+'{')
    css=re.sub(r'@media\(max-width:720px\)\{header[^}]*\}[^}]*\}\}','',css)
    css=css.replace('.busca{margin-top:-60px;','.busca{margin-top:-40px;position:relative;z-index:2;')
    css+='\n.seven-tool{font-family:inherit;color:var(--navy);background:var(--fundo);padding:0 0 30px}\n.seven-tool .wrap{max-width:1140px}\n'
    # topo compacto nas páginas internas (a ferramenta aparece logo na primeira tela)
    css+=('\n.elementor .elementor-element.elementor-element-1e14807{--padding-top:150px;--padding-bottom:84px}'
          '\n.elementor .elementor-element-63553737 .elementskit-section-title-wraper .elementskit-section-title{font-size:44px}'
          '\n.elementor .elementor-element.elementor-element-4f2f5064{--width:70%}'
          '\n@media(max-width:767px){.elementor .elementor-element.elementor-element-1e14807{--padding-top:118px;--padding-bottom:70px}'
          '.elementor .elementor-element-63553737 .elementskit-section-title-wraper .elementskit-section-title{font-size:30px}'
          '.elementor .elementor-element.elementor-element-4f2f5064{--width:100%}}\n')

    # --- página inicial
    body_start=home.index('<div data-elementor-type="wp-page"')
    hero_ini=home.index('<span id="inicio"')
    hero_fim=re.compile(r'<div class="elementor-element elementor-element-\w+ [^"]*e-parent').search(home,hero_ini+50).start()
    foot_ini=home.rfind('<div',0,home.index('data-id="494a15c3"'))
    head=home[:body_start]; cab=home[body_start:hero_ini]; hero=home[hero_ini:hero_fim]; resto=home[foot_ini:]

    # textos do topo
    hero=hero.replace('<span id="inicio" class="seven-ancora"></span>','')
    hero=hero.replace('>Bem-vindo à Seven Contabilidade</h2>','>'+selo+'</h2>')
    hero=hero.replace('>Contabilidade moderna, segura e eficiente.</h1>','>'+titulo+'</h1>')
    hero=re.sub(r'<p data-start="216" data-end="381">.*?</p>','<p>'+texto+'</p>',hero,flags=re.S)
    hero=re.sub(r'<div class="elementor-element elementor-element-7b23de3 .*?</a>\s*</div>','',hero,flags=re.S)
    hero=hero.replace('<span class="elementor-button-text">Saber mais</span>','<span class="elementor-button-text">Consultar agora</span>')
    hero=re.sub(r'(class="elementor-button elementor-button-link[^"]*" href=")([^"]*)(")',r'\1#q\3',hero,1).replace('href="#q" target="_blank" rel="noopener"','href="#q"')

    page=head+cab+hero+'<section class="seven-tool"><div class="wrap">'+main+'</div></section>'+resto

    # caminhos relativos (a ferramenta fica dois níveis abaixo)
    page=re.sub(r'((?:src|href|content|srcset)=["\'])(wp-content|wp-includes|marca)/',r'\1'+R+r'\2/',page)
    page=re.sub(r'(,\s*)(wp-content/)',r'\1'+R+r'\2',page)   # demais itens de srcset
    page=page.replace('"wp-content\\/','"'+R.replace('/','\\/')+'wp-content\\/')
    page=re.sub(r'url\((["\']?)(wp-content|wp-includes)/',r'url(\1'+R+r'\2/',page)
    page=re.sub(r'href="(ferramentas/simples-nacional/|suporte/|privacidade/|pdf/)"',lambda m:'href="'+R+m.group(1)+'"',page)
    page=re.sub(r'href="#(inicio|sobre|servicos|contato|faq)"',r'href="'+R+r'#\1"',page)
    # título e descrição
    page=re.sub(r'<title>.*?</title>','<title>'+titulo_aba+'</title>',page,1,re.S)
    page=re.sub(r'(<meta name="description" content=")[^"]*','\\1'+descricao,page,1)
    page=re.sub(r'<link rel="canonical"[^>]*>','',page)
    page=page.replace('href="favicon.ico"','href="'+R+'favicon.ico"')
    page=page.replace('</head>','<style id="ferramenta-cnae">'+css+'</style>\n</head>',1)
    page=page.replace('</body>','<script>'+script+'</script>\n</body>',1)
    open(saida,'w',encoding='utf-8').write(page)
    print('ok',len(page))


gerar('tools/ferramenta-cnae-conteudo.html','ferramentas/simples-nacional/index.html','../../',
      'Ferramentas Seven · gratuito','Consulta de CNAE no Simples Nacional',
      'Digite o código ou a atividade e veja a descrição oficial do IBGE, se o CNAE é permitido no Simples Nacional e se a atividade pode ser MEI.',
      'Consulta de CNAE no Simples Nacional | Seven Contabilidade',
      'Digite o código ou a atividade e veja a descrição oficial do CNAE, se ele é permitido no Simples Nacional e se pode ser MEI. Ferramenta gratuita da Seven Contabilidade, Marabá - PA.')
if os.path.exists('tools/suporte-conteudo.html'):
    os.makedirs('suporte',exist_ok=True)
    gerar('tools/suporte-conteudo.html','suporte/index.html','../',
          'Atendimento Seven','Suporte remoto',
          'Baixe o Seven Acesso, abra o programa e informe o seu número ao atendente. Em poucos segundos a nossa equipe consegue te ajudar direto no seu computador.',
          'Suporte remoto | Seven Contabilidade',
          'Baixe o Seven Acesso para receber atendimento remoto da Seven Contabilidade, em Marabá - PA.')
if os.path.exists('tools/privacidade-conteudo.html'):
    os.makedirs('privacidade',exist_ok=True)
    gerar('tools/privacidade-conteudo.html','privacidade/index.html','../',
          'Seven Contabilidade','Política de Privacidade',
          'Como tratamos e protegemos os dados de quem acessa o nosso site, de acordo com a Lei Geral de Proteção de Dados (LGPD).',
          'Política de Privacidade | Seven Contabilidade',
          'Política de Privacidade do site da Seven Contabilidade, conforme a LGPD (Lei nº 13.709/2018).')
if os.path.exists('tools/pdf-conteudo.html'):
    gerar('tools/pdf-conteudo.html','pdf/index.html','../',
          'Ferramentas Seven · gratuito','Seven PDF Studio',
          'Junte, divida, digitalize, converta e reconheça texto em PDFs. Tudo é processado no seu navegador: nenhum documento é enviado para servidor.',
          'Seven PDF Studio | Seven Contabilidade',
          'Ferramenta gratuita da Seven Contabilidade para juntar, dividir, comprimir, numerar e converter PDFs, com reconhecimento de texto (OCR), direto no navegador.')
