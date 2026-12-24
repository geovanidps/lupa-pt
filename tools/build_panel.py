"""Regenera DATA do painel a partir de data/real + saída do CLI.
Idempotente: substitui const DATA e textos de origem/rodapé."""
import json, re, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
html_path=ROOT/"index.html"; html=html_path.read_text(encoding="utf-8")
cli=json.loads(subprocess.run([sys.executable,"-m","lupa_pt.cli"],cwd=ROOT,
    capture_output=True,text=True,check=True).stdout)
contracts=json.loads((ROOT/"data/real/contracts.json").read_text(encoding="utf-8"))
appts=json.loads((ROOT/"data/real/appointments.json").read_text(encoding="utf-8"))
old=json.loads(re.search(r"const DATA=(\{.*?\});\n",html,re.S).group(1))
_srcs=[dict(s) for s in old["sources"]]
for s in _srcs:
    if s["nome"]=="Nomeações XXV Governo":
        s["uso"]="Gabinetes de vários ministérios: cargos, datas, diploma e rendimento publicado oficialmente"
for _nome,_url in [
 ("Nomeações — Educação, Ciência e Inovação","https://portugal.gov.pt/gc25/governo/nomeacoes/educacao-ciencia-e-inovacao"),
 ("Nomeações — Negócios Estrangeiros","https://portugal.gov.pt/gc25/governo/nomeacoes/negocios-estrangeiros"),
 ("Nomeações — Presidência","https://portugal.gov.pt/gc25/governo/nomeacoes/presidencia"),
 ("Nomeações — Administração Interna","https://portugal.gov.pt/gc25/governo/nomeacoes/ministro-da-administracao-interna"),
 ("Nomeações — Defesa Nacional","https://portugal.gov.pt/gc25/governo/nomeacoes/ministro-da-defesa-nacional"),
 ("Nomeações — Ambiente e Energia","https://portugal.gov.pt/gc25/governo/nomeacoes/ambiente-e-energia"),
 ("Nomeações — Justiça","https://portugal.gov.pt/gc25/governo/nomeacoes/ministra-da-justica"),
 ("Nomeações — Infraestruturas e Habitação","https://portugal.gov.pt/gc25/governo/nomeacoes/infraestruturas-e-habitacao")]:
    if not any(s["url"]==_url for s in _srcs):
        _srcs.append({"nome":_nome,"tipo":"Página oficial (API não confirmada)","url":_url,
                      "uso":"Gabinete do ministro: cargos, datas, diploma e rendimento publicado oficialmente"})
data={"cli":cli,"contracts":contracts,"appointments":appts,"sources":_srcs,
 "proveniencia":"Recorte real oficial extraído em 22/12/2026: Portal BASE/IMPIC via dados.gov.pt e páginas oficiais de nomeações de vários gabinetes/ministérios do XXV Governo. Ver data/real/PROVENIENCIA.md."}
html=re.sub(r"const DATA=\{.*?\};\n","const DATA="+json.dumps(data,ensure_ascii=False)+";\n",html,count=1,flags=re.S)
html=html.replace("<span>Dados sintéticos de amostra</span>","<span>Dados reais públicos oficiais (recorte)</span>")
html=html.replace("<h2>🧾 Contratos da amostra</h2>","<h2>🧾 Contratos reais do recorte — clique em Detalhe</h2>")
html=html.replace("<h2>🏛️ Nomeações da amostra</h2>","<h2>🏛️ Nomeações reais publicadas oficialmente</h2>")
# secção de detalhe do contrato (idempotente)
if 'id="contratoDetalhe"' not in html:
    html=html.replace('<div class="card scroll"><table id="tabContratos"></table></div>',
      '<div class="card scroll"><table id="tabContratos"></table></div>\n'
      '<section class="card" id="contratoDetalhe" aria-live="polite"><h3>Detalhe do contrato</h3>'
      '<p class="mut">Clique em “Detalhe” num contrato para ver entidade, fornecedor, procedimento, objeto, valores, datas, prazo, modificações, link oficial e os sinais de revisão identificados, com fatores e evidências.</p></section>')
# rodapé obrigatório
footer=('<footer><strong>Estes dados são públicos.</strong> O lupa-pt apenas correlaciona dados públicos '
 'oficiais (Portal BASE/IMPIC via dados.gov.pt, Diário da República e portugal.gov.pt) para gerar '
 '<strong>sinais de revisão</strong> para auditoria humana. Sinal de revisão não é prova de irregularidade, '
 'fraude, crime ou sonegação, e não imputa conduta a nenhuma pessoa ou empresa. '
 'Fontes oficiais em cada registo e na secção de fontes. Homologação, sem publicação.</footer>')
html=re.sub(r"<footer>.*?</footer>",footer,html,count=1,flags=re.S)
# privacidade: rendimentos oficiais; sem identificador fiscal pessoal
html=html.replace("Sem rendimentos, contactos, documentos, dados sensíveis ou de saúde.",
 "Rendimentos só quando publicados oficialmente para o cargo; nenhum identificador fiscal pessoal é recolhido ou exibido; sem contactos, documentos, dados sensíveis ou de saúde.")
html=html.replace("amostras sintéticas nesta homologação;","recorte real oficial nesta homologação;")
# tabela contratos com nomes + botão detalhe; nomeações com rendimento oficial
old_tab=re.search(r'table\("tabContratos".*?\ntable\("tabNomeacoes".*?\n',html,re.S)
new_tab='''function contractDetail(c){const box=$("contratoDetalhe");box.replaceChildren();
box.append(el("h3","Contrato "+c.id+" — detalhe completo"));
const rows=[["Entidade adjudicante",(c.nome_adjudicante||"")+" · NIPC "+c.nipc_adjudicante],
["Fornecedor (pessoa coletiva)",(c.nome_adjudicatario||"")+" · NIPC "+c.nipc_adjudicatario],
["Procedimento",c.procedimento_original||c.procedimento],["Objeto",c.objeto],
["Preço base",c.preco_base==null?"não publicado na fonte":eur(+c.preco_base)],
["Preço contratual",eur(+c.preco_contratual||0)],
["Preço total efetivo",c.preco_total_efetivo?eur(+c.preco_total_efetivo):"não publicado/zero na fonte"],
["Data de celebração",c.data_celebracao],["Data de publicação",c.data_publicacao||"não publicada na fonte"],
["Prazo de execução (dias)",c.prazo_dias??"não publicado na fonte"],
["CPV",(c.cpv||"")+" "+(c.cpv_descricao||"")],["Fundamentação",c.fundamentacao||"não publicada na fonte"],
["Local de execução",(c.local_execucao||[]).join("; ")||"não publicado na fonte"],
["Modificações",(c.modificacoes&&c.modificacoes.length)?JSON.stringify(c.modificacoes):(c.modificacoes_nota||"sem modificações no registo extraído")],
["Titulares/donos do fornecedor","sem fonte pública oficial confirmada (RCBE restrito); nenhuma relação societária afirmada"]];
const t=el("table");rows.forEach(([k,v])=>{const tr=el("tr");tr.append(el("th",k),el("td",String(v??"")));t.append(tr)});box.append(t);
const p=el("p");const a=el("a","Documento oficial no Portal BASE: "+c.url_oficial);a.href=c.url_oficial;a.target="_blank";a.rel="noopener noreferrer";p.append(a);box.append(p);
box.append(el("h3","Sinais de revisão identificados neste contrato"));
const rel=alerts.filter(x=>(x.evidencias||[]).includes(c.id));
if(!rel.length)box.append(el("p","Nenhum sinal de revisão disparado para este contrato no recorte analisado. Isto não certifica regularidade; apenas nenhuma regra interna do sistema disparou.","mut"));
rel.forEach(x=>{const d=el("details");d.open=true;d.append(el("summary",x.regra+" · score "+x.score.toFixed(2)+" · "+x.titulo));
const ul=el("ul");(x.fatores||[]).forEach(f=>ul.append(el("li",f)));d.append(ul);
d.append(el("p","Evidências (IDs oficiais): "+(x.evidencias||[]).join(", "),"mut"));
(x.links_oficiais||[]).forEach(u=>{const pp=el("p");const l=el("a",u);l.href=u;l.target="_blank";l.rel="noopener noreferrer";pp.append(l);d.append(pp)});
d.append(el("p","Tipo: sinal de revisão — anomalia estatística para revisão humana, nunca irregularidade provada.","mut"));box.append(d)});
box.scrollIntoView({behavior:"smooth",block:"start"})}
(function(){const t=$("tabContratos");const tr=el("tr");
["ID","Data","Entidade adjudicante","Fornecedor","Procedimento","Objeto","Valor",""].forEach(h=>tr.append(el("th",h)));t.append(tr);
contracts.forEach(c=>{const row=el("tr");
[c.id,c.data_celebracao,(c.nome_adjudicante||"")+" ("+c.nipc_adjudicante+")",(c.nome_adjudicatario||"")+" ("+c.nipc_adjudicatario+")",c.procedimento_original||c.procedimento,c.objeto,eur(+c.preco_contratual||0)].forEach(v=>row.append(el("td",String(v??""))));
const td=el("td");const b=el("button","Detalhe");b.type="button";b.onclick=()=>contractDetail(c);td.append(b);row.append(td);t.append(row)})})();
table("tabNomeacoes",["Data","Nome público","Cargo","Gabinete/órgão","Rendimento bruto oficial","Rendimento líquido oficial","Diploma / fonte"],
appts.map(a=>[a.data_efeitos,a.nome_completo,a.cargo,a.gabinete_ou_orgao,
a.rendimento_bruto_eur==null?"não publicado na fonte":eur(+a.rendimento_bruto_eur),
a.rendimento_liquido_eur==null?"não publicado na fonte":eur(+a.rendimento_liquido_eur),
a.diploma_referencia+" · "+a.url_fonte]));
'''
html=re.sub(r"appts\.map\(a=>\[a\.data_efeitos,a\.nome_completo,a\.cargo,a\.gabinete_ou_orgao,a\.tipo_ato,a\.diploma_referencia\]\)\);\n","",html)
if old_tab:
    html=html[:old_tab.start()]+new_tab+html[old_tab.end():]
elif "contractDetail" not in html:
    raise SystemExit("tabelas não encontradas")
# teia com nomes reais
html=html.replace('add("EntidadePublica:"+c.nipc_adjudicante,"EntidadePublica",c.nipc_adjudicante);',
 'add("EntidadePublica:"+c.nipc_adjudicante,"EntidadePublica",c.nome_adjudicante||c.nipc_adjudicante,{nipc:c.nipc_adjudicante});')
html=html.replace('add("Fornecedor:"+c.nipc_adjudicatario,"Fornecedor",c.nipc_adjudicatario,{titulares:"sem fonte pública confirmada"});',
 'add("Fornecedor:"+c.nipc_adjudicatario,"Fornecedor",c.nome_adjudicatario||c.nipc_adjudicatario,{nipc:c.nipc_adjudicatario,titulares:"sem fonte pública confirmada"});')
html=html.replace('bars("chartEnt",sumBy("nipc_adjudicante"),eur);bars("chartForn",sumBy("nipc_adjudicatario"),eur);',
 'function sumByName(nk,ik){const m={};contracts.forEach(c=>{const k=(c[nk]||c[ik])+" ("+c[ik]+")";m[k]=(m[k]||0)+(+c.preco_contratual||0)});return Object.entries(m).sort((a,b)=>b[1]-a[1]).slice(0,6)}\nbars("chartEnt",sumByName("nome_adjudicante","nipc_adjudicante"),eur);bars("chartForn",sumByName("nome_adjudicatario","nipc_adjudicatario"),eur);')

# --- Ajustes 22/12 (5a versao): so RGPD + detalhe do alerta passo a passo ---
if 'id="alertaDetalhe"' not in html:
    html=html.replace('<p class="mut" id="contagem"></p><section class="alerts" id="alertas"></section>',
      '<p class="mut" id="contagem"></p><section class="alerts" id="alertas"></section>\n'
      '<section class="card" id="alertaDetalhe" aria-live="polite" style="margin-top:12px"></section>')
JS = r"""
/* Detalhe do alerta: por que foi sinalizado, passo a passo */
let alertaAtual=0;
function renderAlertExplanation(box,a){const d=a.detalhe||{};
 const sec=(titulo)=>{const h=el("h4",titulo);h.style.margin="14px 0 4px";box.append(h)};
 if(d.descricao_regra){sec("Por que foi sinalizado");box.append(el("p",d.descricao_regra))}
 const t=el("table");
 [["Regra",a.regra+" · score "+a.score.toFixed(2)+" · sinal de revisão"],
  ["Limiar configurado",d.limiar_configurado||"não registado"],
  ["Valor observado",d.valor_observado||"não registado"],
  ["Comparação",d.comparacao||"não registada"]].forEach(([k,v])=>{
  const tr=el("tr");tr.append(el("th",k),el("td",String(v)));t.append(tr)});
 box.append(t);
 if(d.passo_a_passo&&d.passo_a_passo.length){sec("Passo a passo");
  const ol=el("ol");d.passo_a_passo.forEach(s=>ol.append(el("li",s)));box.append(ol)}
 sec("Fatores");const ul=el("ul");(a.fatores||[]).forEach(f=>ul.append(el("li",f)));box.append(ul);
 sec("Evidências (IDs oficiais)");box.append(el("p",(a.evidencias||[]).join(", ")||"sem evidências"));
 (a.links_oficiais||[]).forEach(u=>{if(/^https:\/\//.test(u)){const pp=el("p");
  const l=el("a","Documento oficial: "+u);l.href=u;l.target="_blank";l.rel="noopener noreferrer";
  pp.append(l);box.append(pp)}});
 sec("Correlação com funcionários públicos/nomeados e empresas terceiras");
 box.append(el("p",d.correlacao||"Sem correlação direta confirmada nesta fonte."));
 if(d.o_que_verificar&&d.o_que_verificar.length){sec("O que verificar na revisão humana");
  const v=el("ul");d.o_que_verificar.forEach(s=>v.append(el("li",s)));box.append(v)}
 sec("O que este sinal NÃO significa");
 box.append(el("p",d.o_que_nao_significa||"Não é prova de irregularidade ou fraude."))}
function showAlertDetail(i,scroll){if(!alerts.length)return;
 alertaAtual=Math.max(0,Math.min(alerts.length-1,i));const a=alerts[alertaAtual];
 const box=$("alertaDetalhe");box.replaceChildren();
 box.append(el("h3","Detalhe do alerta "+(alertaAtual+1)+" de "+alerts.length+" — por que foi sinalizado"));
 box.append(el("span",a.regra,"chip"),el("h3",a.titulo));
 renderAlertExplanation(box,a);
 const nav=el("p");const prev=el("button","← Alerta anterior");prev.type="button";
 prev.disabled=alertaAtual===0;prev.onclick=()=>showAlertDetail(alertaAtual-1,false);
 const next=el("button","Alerta seguinte →");next.type="button";
 next.disabled=alertaAtual===alerts.length-1;next.onclick=()=>showAlertDetail(alertaAtual+1,false);
 nav.append(prev,document.createTextNode(" "),next);box.append(nav);
 if(scroll)box.scrollIntoView({behavior:"smooth",block:"start"})}
"""
if "function showAlertDetail" not in html:
    html=html.replace("let filtered=[];", JS+"let filtered=[];")
    html=html.replace('const d=el("details");d.append(el("summary","Fatores, evidências e links oficiais"));',
      'const bd=el("button","Ver detalhe do alerta");bd.type="button";'
      'bd.onclick=()=>showAlertDetail(alerts.indexOf(a),true);c.append(bd);'
      'const d=el("details");d.append(el("summary","Por que foi sinalizado: limiar, valor observado, comparação e passo a passo"));'
      'renderAlertExplanation(d,a);')
    _old_card = """const ul=el("ul");(a.fatores||[]).forEach(f=>ul.append(el("li",f)));d.append(ul);
if(a.evidencias&&a.evidencias.length)d.append(el("p","Evidências: "+a.evidencias.join(", "),"mut"));
(a.links_oficiais||[]).forEach(u=>{if(/^https:\\/\\//.test(u)){const p=el("p");const link=el("a",u);link.href=u;link.target="_blank";link.rel="noopener noreferrer";p.append(link);d.append(p)}});
d.append(el("p","Tipo: "+a.tipo+" · revisão humana necessária.","mut"));c.append(d);box.append(c)})}"""
    _new_card = """d.append(el("p","Tipo: "+a.tipo+" · revisão humana necessária.","mut"));c.append(d);box.append(c)})}"""
    assert _old_card in html, "cartao antigo nao encontrado"
    html=html.replace(_old_card,_new_card)
    _old_rel = """rel.forEach(x=>{const d=el("details");d.open=true;d.append(el("summary",x.regra+" · score "+x.score.toFixed(2)+" · "+x.titulo));
const ul=el("ul");(x.fatores||[]).forEach(f=>ul.append(el("li",f)));d.append(ul);
d.append(el("p","Evidências (IDs oficiais): "+(x.evidencias||[]).join(", "),"mut"));
(x.links_oficiais||[]).forEach(u=>{const pp=el("p");const l=el("a",u);l.href=u;l.target="_blank";l.rel="noopener noreferrer";pp.append(l);d.append(pp)});
d.append(el("p","Tipo: sinal de revisão — anomalia estatística para revisão humana, nunca irregularidade provada.","mut"));box.append(d)});"""
    _new_rel = """rel.forEach(x=>{const d=el("details");d.open=true;d.append(el("summary",x.regra+" · score "+x.score.toFixed(2)+" · "+x.titulo+" — por que foi sinalizado"));
renderAlertExplanation(d,x);
const bd=el("button","Abrir na secção Detalhe do alerta");bd.type="button";
bd.onclick=()=>showAlertDetail(alerts.indexOf(x),true);d.append(bd);box.append(d)});
if(!rel.length)box.append(el("p","Correlação com funcionários públicos/nomeados e empresas terceiras: sem correlação direta confirmada nesta fonte para este contrato.","mut"));"""
    assert _old_rel in html, "detalhe contrato antigo nao encontrado"
    html=html.replace(_old_rel,_new_rel)
    html=html.replace('["fRegra","fScore","fBusca","fOrd"].forEach(id=>$(id).addEventListener("input",render));render();',
      '["fRegra","fScore","fBusca","fOrd"].forEach(id=>$(id).addEventListener("input",render));render();showAlertDetail(0,false);')
html_path.write_text(html,encoding="utf-8")
print(f"painel: contratos={len(contracts)} nomeacoes={len(appts)} alertas={len(cli['alertas'])} nos={cli['nos_grafo']} arestas={cli['arestas_grafo']}")
