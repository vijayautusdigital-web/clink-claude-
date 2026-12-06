import json,glob,os,re,shutil,html,urllib.parse
S=json.load(open('content/settings.json'));U=S['url'].rstrip('/');O='dist'
shutil.rmtree(O,ignore_errors=True);shutil.copytree('static',O)
e=html.escape;q=urllib.parse.quote
def load(d,k):return sorted([json.load(open(f)) for f in glob.glob(f'content/{d}/*.json')],key=k)
P=load('products',lambda x:x.get('order',99));B=load('blog',lambda x:x['date'])[::-1]
def md(t):
    o=[]
    for b in re.split(r'\n\s*\n',(t or '').strip()):
        o.append(f'<h3>{e(b[4:])}</h3>' if b.startswith('### ') else f'<h2>{e(b[3:])}</h2>' if b.startswith('## ') else f'<p>{e(b)}</p>')
    return ''.join(o)
def wa(m):return f"https://wa.me/{S['whatsapp']}?text={q(m)}"
def jl(o):return '<script type="application/ld+json">'+json.dumps(o,ensure_ascii=False)+'</script>'
def img(s,a,c='',w=800,h=800,pri=False):return f'<img src="{e(s)}" alt="{e(a)}" width="{w}" height="{h}" class="{c}"'+(' fetchpriority="high"' if pri else '')+'>'
def video(p):
    if not p.get('video'):return ''
    i='v-'+p['slug'];t=p.get('transcript','')
    return (f'<figure class="vid"><video id="{i}" src="{e(p["video"])}" poster="{e(p.get("poster") or p["image"])}" preload="metadata" playsinline width="720" height="1280"></video>'
      f'<button type="button" class="pp" data-for="{i}" aria-label="Play or pause video of {e(p["title"])}">Play</button></figure>'
      +(f'<details class="tr"><summary>Video transcript</summary><p>{e(t)}</p></details>' if t else ''))
def card(p):return f'<li class="card">{img(p["image"],p["image_alt"])}<h3><a href="/products/{p["slug"]}/">{e(p["title"])}</a></h3><span class="price">₹{p["price"]}</span><br><a class="btn" href="{wa("Hi clink.n.co, I want to order: "+p["title"])}">Order on WhatsApp</a></li>'
URLS=[]
def page(path,title,desc,h1,body,crumbs=(),ld=(),image=None,home=False):
    url=f'{U}/{path}/' if path else U+'/';URLS.append(url)
    bc=[('Home','')]+list(crumbs);sch=list(ld)
    org={"@context":"https://schema.org","@type":"Organization","name":"clink.n.co","url":U,"sameAs":[S['instagram']]}
    if home:sch.append(org)
    nav=''
    if crumbs:
        nav='<nav class="crumbs w" aria-label="Breadcrumb">'+' / '.join(f'<a href="{U}/{p+"/" if p else ""}">{e(n)}</a>' for n,p in bc[:-1])+' / '+e(bc[-1][0])+'</nav>'
        sch.append({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":f'{U}/{p+"/" if p else ""}'} for i,(n,p) in enumerate(bc)]})
    og=image or '/uploads/placeholder.svg'
    logo='<img src="/uploads/logo.png" alt="clink.n.co logo" width="120" height="40">' if os.path.exists('static/uploads/logo.png') else 'clink.n.co'
    ident='<script defer src="https://identity.netlify.com/v1/netlify-identity-widget.js"></script><script>window.netlifyIdentity&&netlifyIdentity.on("init",function(u){u||netlifyIdentity.on("login",function(){location.href="/admin/"})})</script>' if home else ''
    out=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large"><meta property="og:type" content="website"><meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{U}{og}"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:wght@400;500&display=swap"><link rel="stylesheet" href="/style.css">{"".join(jl(s) for s in sch)}</head><body>
<header><div class="w hd"><a class="logo" href="/">{logo}</a><nav aria-label="Main"><a href="/">Home</a><a href="/products/">Collections</a><a href="/blog/">Blogs</a><a href="/about/">About</a><a href="/contact/">Contact</a></nav><a class="btn o sm" href="{wa("Hi clink.n.co")}">WhatsApp</a></div></header>
{nav}<main class="w">{("<h1>"+e(h1)+"</h1>") if h1 else ""}{body}</main>
<footer><div class="w"><p>© clink.n.co. Cute keychains at very low prices.</p><a href="{S['instagram']}" rel="noopener">Instagram</a><a href="{wa("Hi clink.n.co")}">WhatsApp 9810690926</a><a href="/products/">Products</a><a href="/blog/">Blog</a><a href="/contact/">Contact</a></div></footer>
<script src="/site.js" defer></script>{ident}</body></html>'''
    d=f'{O}/{path}' if path else O;os.makedirs(d,exist_ok=True);open(d+'/index.html','w').write(out)
def faq():
    return '<h2>Frequently asked questions</h2>'+''.join(f'<details><summary>{e(f["q"])}</summary><p>{e(f["a"])}</p></details>' for f in S['faqs'])
FAQLD={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":f['q'],"acceptedAnswer":{"@type":"Answer","text":f['a']}} for f in S['faqs']]}
# Home
fv=next((p for p in P if p.get('video')),None)
vid=f'<h2>Watch our keychains</h2><div class="two">{video(fv)}<div><h3>{e(fv["title"])}</h3><p>{e(fv["description"])}</p><a class="btn" href="/products/{fv["slug"]}/">See details</a></div></div>' if fv else ''
home=(f'<div class="two top"><div><p class="eye">Clink n Co · Accessories</p><h1>Keychains that keep your favourites close.</h1><p>Cute keychains at very low prices. Pick your colour and order in one tap on WhatsApp.</p><a class="btn" href="{wa("Hi clink.n.co, I want to order a keychain")}">Order on WhatsApp</a><a class="btn o" href="/products/">See all keychains</a></div>'
  f'{img(P[0]["image"],P[0]["image_alt"],"hero-img",pri=True) if P else ""}</div>'
  '<h2>Our keychains</h2><ul class="grid">'+''.join(card(p) for p in P)+'</ul>'+vid+
  f'</main><div class="band"><div class="w"><strong>200+ happy customers</strong><p>Join them. Grab your keychain today.</p><a class="btn" href="{wa("Hi clink.n.co, I want to order")}">Order now</a></div></div><main class="w">'
  '<h2>Why choose clink.n.co</h2><h3>Very low prices</h3><p>Every keychain is priced to be easy on your wallet.</p><h3>Many colours</h3><p>Pick the colour you love.</p><h3>Easy ordering</h3><p>Just send us a WhatsApp message.</p>'
  '<h2>From our blog</h2><ul>'+''.join(f'<li><a href="/blog/{b["slug"]}/">{e(b["title"])}</a></li>' for b in B[:3])+'</ul>'+faq())
page('','clink.n.co | Cute Keychains at Very Low Prices','Buy cute keychains at very low prices. Many colours. Order easily on WhatsApp. Trusted by 200+ happy customers.','',home,ld=[FAQLD],home=True)
# Products
rows=''.join(f'<tr><td><a href="/products/{p["slug"]}/">{e(p["title"])}</a></td><td>{e(", ".join(p["colors"]))}</td><td>₹{p["price"]}</td><td><a href="{wa("Hi clink.n.co, I want to order: "+p["title"])}">Order</a></td></tr>' for p in P)
page('products','Keychains Price List and Colours | clink.n.co','See every clink.n.co keychain with price and colour options. Order on WhatsApp.','All Keychains',
  f'<p>Compare prices and colours. Tap Order to message us.</p><table><tr><th>Product</th><th>Colour options</th><th>Price</th><th>Order</th></tr>{rows}</table><h2>Photos</h2><ul class="grid">'+''.join(card(p) for p in P)+'</ul>',[('Products','products')])
for p in P:
    ld={"@context":"https://schema.org","@type":"Product","name":p['title'],"description":p['description'],"image":U+p['image'],"color":p['colors'],"offers":{"@type":"Offer","priceCurrency":"INR","price":str(p['price']),"availability":"https://schema.org/InStock","url":f'{U}/products/{p["slug"]}/'}}
    cols=''.join(f'<li>{e(c)}</li>' for c in p['colors'])
    page(f'products/{p["slug"]}',f'{p["title"]} – ₹{p["price"]} | clink.n.co',p['description'],'',
      f'<div class="two top">{img(p["image"],p["image_alt"],"hero-img",pri=True)}<div><p class="eye">Clink n Co · Accessories</p><h1>{e(p["title"])}</h1><p class="price">₹{p["price"]}</p><p>{e(p["description"])}</p><h2>Details of {e(p["title"])}</h2><a class="btn full" href="{wa("Hi clink.n.co, I want to order: "+p["title"])}">Enquire about this keychain on WhatsApp ↗</a><dl class="spec"><dt>Colours</dt><dd>{e(", ".join(p["colors"]))}</dd><dt>Material</dt><dd>{e(p.get("material") or "Metal")}</dd><dt>Design</dt><dd>{e(p.get("design") or "Cute and simple")}</dd><dt>Gift idea</dt><dd>{e(p.get("gift") or "Collectible or gift")}</dd></dl><p class="sm">Expected delivery: 2–5 days. Please confirm availability and delivery details on WhatsApp.</p></div></div>{video(p)}{md(p.get("body"))}<p><a href="/products/">See all keychains</a> or read our <a href="/blog/">blog</a>.</p>',
      [('Products','products'),(p['title'],f'products/{p["slug"]}')],[ld],p['image'])
# Blog
page('blog','Keychain Blog | clink.n.co','Tips, ideas and news about keychains and accessories from clink.n.co.','Our Blog','<ul class="grid">'+''.join(f'<li class="card">{img(b["image"],b["image_alt"])}<h3><a href="/blog/{b["slug"]}/">{e(b["title"])}</a></h3><p>{e(b["description"])}</p></li>' for b in B)+'</ul>',[('Blog','blog')])
for b in B:
    ld={"@context":"https://schema.org","@type":"BlogPosting","headline":b['title'],"datePublished":b['date'],"image":U+b['image'],"description":b['description'],"author":{"@type":"Organization","name":"clink.n.co"}}
    page(f'blog/{b["slug"]}',f'{b["title"]} | clink.n.co',b['description'],b['title'],f'<p><small>{b["date"]}</small></p>{img(b["image"],b["image_alt"],"hero-img")}{md(b["body"])}<p>See our <a href="/products/">keychains</a>.</p>',[('Blog','blog'),(b['title'],f'blog/{b["slug"]}')],[ld],b['image'])
page('about','About clink.n.co | Low Price Keychains','Learn about clink.n.co, an Instagram brand selling cute keychains at very low prices.','About clink.n.co',md(S['about']),[('About','about')])
page('contact','Contact clink.n.co | Order on WhatsApp','Contact clink.n.co on WhatsApp 9810690926, Instagram or the form.','Contact Us',
  f'<p>Order fastest on WhatsApp.</p><a class="btn" href="{wa("Hi clink.n.co")}">WhatsApp 9810690926</a><a class="btn o" href="{S["instagram"]}" rel="noopener">Instagram</a><h2>Send a message</h2>'
  '<form name="contact" method="POST" data-netlify="true" netlify-honeypot="bot-field"><input type="hidden" name="form-name" value="contact"><p hidden><label>Skip <input name="bot-field"></label></p>'
  '<label for="n">Your name</label><input id="n" name="name" required><label for="p">Phone or email</label><input id="p" name="contact" required><label for="m">Message</label><textarea id="m" name="message" rows="5" required></textarea><p><button class="btn" type="submit">Send message</button></p></form>'+faq(),[('Contact','contact')],[FAQLD])
open(O+'/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{u}</loc></url>' for u in URLS)+'</urlset>')
open(O+'/robots.txt','w').write(f'User-agent: *\nAllow: /\nDisallow: /admin/\nSitemap: {U}/sitemap.xml\n')
print(len(URLS),'pages built')
