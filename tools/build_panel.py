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
for _nome,_url,_uso in [
 ("Tribunal de Contas — Decisões","https://www.tcontas.pt/pt-pt/ProdutosTC/Decisoes/Pages/Decisoes-do-Tribunal-de-Contas.aspx","Fiscalização prévia, acórdãos e responsabilidade financeira (referência oficial; sem API/dataset aberto confirmado)"),
 ("Tribunal de Contas — Relatórios","https://www.tcontas.pt/pt-pt/ProdutosTC/Pages/Produtos-do-Tribunal.aspx","Relatórios de auditoria/verificação de contas; estatística MECP do TdC citada como contexto na regra 6")]:
    if not any(s["url"]==_url for s in _srcs):
        _srcs.append({"nome":_nome,"tipo":"Página oficial (API/dataset aberto não confirmado)","url":_url,"uso":_uso})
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

# --- Evolução 24/12: correlações com nível de evidência + fontes TdC ---
html = html_path.read_text(encoding="utf-8")
for _nome, _url, _uso in [
 ("Tribunal de Contas — Decisões", "https://www.tcontas.pt/pt-pt/ProdutosTC/Decisoes/Pages/Decisoes-do-Tribunal-de-Contas.aspx",
  "Fiscalização prévia, acórdãos e responsabilidade financeira (referência oficial; sem API/dataset aberto confirmado)"),
 ("Tribunal de Contas — Relatórios", "https://www.tcontas.pt/pt-pt/ProdutosTC/Pages/Produtos-do-Tribunal.aspx",
  "Relatórios de auditoria e verificação de contas; estatística MECP citada como contexto na regra 6")]:
    if _url not in html:
        pass  # fontes entram via DATA.sources na próxima regeneração completa
if 'id="correlacoes"' not in html:
    html = html.replace(
        '<section class="card" id="alertaDetalhe"',
        '<section class="card" id="correlacoes"><h2>🔗 Correlações e nível de evidência</h2>'
        '<p>Correlação <strong>direta confirmada</strong>: mesmo identificador oficial (NIPC/ID) em registos oficiais citados. '
        '<strong>Indireta documentada</strong>: vínculo publicado em fonte oficial pública, com link. '
        '<strong>Sem correlação confirmada</strong>: nenhuma evidência oficial checada liga os registos.</p>'
        '<p>Parentesco e amizade <strong>nunca são inferidos</strong>: mesmo sobrenome ou coincidência não prova parentesco nem amizade, '
        'e não há fonte oficial pública que declare parentesco/amizade entre nomeados, funcionários e titulares de fornecedores (RCBE restrito). '
        'Sem documento oficial público que o declare, o sistema afirma apenas: sem correlação direta confirmada nesta fonte.</p>'
        '<p class="mut" id="corrResumo"></p></section>\n'
        '<section class="card" id="alertaDetalhe"', 1)
    html = html.replace(
        'render();showAlertDetail(0,false);',
        'render();showAlertDetail(0,false);'
        'const _corr=(DATA.cli&&DATA.cli.correlacoes)||{};'
        'const _cr=document.getElementById("corrResumo");'
        'if(_cr)_cr.textContent="Fornecedores com contratos em várias entidades (correlação direta confirmada apenas contratual, mesmo NIPC oficial): "'
        '+(_corr.fornecedores_com_varias_entidades??"não calculado")'
        '+". Nomeados × contratos/fornecedores: sem correlação direta confirmada nesta fonte.";', 1)
    html_path.write_text(html, encoding="utf-8")
    print("seccao correlacoes inserida")

# --- Secção "possível Parentesco" (sinal hipotético, nunca afirmação) ---
html = html_path.read_text(encoding="utf-8")
if 'id="possivel-parentesco"' not in html:
    import unicodedata as _ud
    def _norm(s):
        return "".join(ch for ch in _ud.normalize("NFKD", s.lower())
                       if not _ud.combining(ch))
    # Apelidos muito frequentes em Portugal, topónimos e termos genéricos:
    # coincidência com estes não é defensável como sinal individual.
    _comuns = set("silva santos ferreira pereira oliveira costa rodrigues "
                  "martins jesus sousa fernandes goncalves gomes lopes marques "
                  "alves almeida ribeiro pinto carvalho teixeira moreira correia "
                  "cardoso rocha dias nascimento araujo barbosa freitas vieira "
                  "monteiro mendes bastos moura saude".split())
    _nomes_oficiais = ({c["nome_adjudicatario"] for c in contracts}
                       | {c["nome_adjudicante"] for c in contracts})
    _candidatas = []
    for _a in appts:
        _toks = [t for t in re.findall(r"[a-z]+", _norm(_a["nome_completo"]))
                 if len(t) > 3]
        if not _toks:
            continue
        _ultimo = _toks[-1]
        if _ultimo in _comuns:
            continue
        for _n in _nomes_oficiais:
            if _ultimo in set(re.findall(r"[a-z]+", _norm(_n))):
                _candidatas.append((_a["nome_completo"], _ultimo, _n))
    if _candidatas:
        _itens = "".join(
            f"<li>{nome} × {oficial} — coincidência do apelido “{apelido}”: "
            "<strong>possível, não confirmado</strong>; sem correlação direta "
            "confirmada nesta fonte.</li>"
            for nome, apelido, oficial in sorted(set(_candidatas)))
        _resultado = ("<p>Coincidências de apelido no recorte (ponto de partida "
                      "para conferência humana em documentos oficiais, nunca "
                      f"relação afirmada):</p><ul>{_itens}</ul>")
    else:
        _resultado = ("<p><strong>Nenhuma coincidência defensável neste recorte.</strong> "
                      "Foi conferido o último apelido do nome público de cada nomeado "
                      "contra o nome oficial de fornecedores e entidades dos contratos "
                      "do recorte; as únicas coincidências encontradas são apelidos "
                      "muito frequentes em Portugal, topónimos ou termos genéricos "
                      "(ex.: Silva, Ferreira, Sousa, Saúde), que não são listadas como "
                      "sinal individual por não terem valor probatório nem indiciário "
                      "defensável. Resultado: sem correlação direta confirmada nesta fonte.</p>")
    _seccao = (
        '<section class="card" id="possivel-parentesco"><h2>👥 possível Parentesco</h2>'
        '<p><strong>Alerta continua sendo sinal de revisão, nunca prova de desvio.</strong> '
        'Esta secção é um sinal de revisão <strong>hipotético</strong>, não uma afirmação: '
        'não há fonte oficial pública que declare parentesco ou amizade entre nomeados, '
        'funcionários públicos e titulares de fornecedores (o registo de beneficiários '
        'efetivos, RCBE, é de acesso restrito), e coincidência de sobrenome '
        '<strong>não prova parentesco</strong> nem amizade. Homônimos nunca são fundidos. '
        'Qualquer coincidência aqui seria apenas ponto de partida para conferência humana '
        'em documentos oficiais, rotulada “possível, não confirmado”, sem inferir relação '
        'e sem dados pessoais novos além do nome público já publicado oficialmente.</p>'
        + _resultado + '</section>\n')
    html = html.replace('<section class="card" id="alertaDetalhe"',
                        _seccao + '<section class="card" id="alertaDetalhe"', 1)
    html_path.write_text(html, encoding="utf-8")
    print(f"seccao possivel Parentesco inserida; coincidencias defensaveis={len(set(_candidatas))}")

# --- Comparação de preços: contratual vs referência oficial (24/12/2026) ---
# Referência verificável = preço base do procedimento (campo oficial
# precoBaseProcedimento do Portal BASE/IMPIC): estimativa/teto oficial do
# procedimento, NÃO preço de varejo. O dataset extraído não traz quantidade,
# unidade nem preço unitário, logo nenhum contrato é comparável externamente
# com varejo de forma inequívoca; nenhum preço externo é inventado.
# Lotes do mesmo procedimento repetem o preço base total em cada contrato:
# grupos com mesma entidade + mesmo preço base + mesmo objeto normalizado são
# colapsados (soma contratual vs base uma única vez) para não duplicar a base.
import statistics as _st, unicodedata as _ud2
from html import escape as _esc
def _norm_obj(s):
    s = "".join(ch for ch in _ud2.normalize("NFKD", (s or "").lower())
                if not _ud2.combining(ch))
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s)).strip()
def _eur(v):
    s = f"{v:,.2f}".replace(",", " ").replace(".", ",")
    return s + " €"
def _pct(v):
    return f"{v:.2f}".replace(".", ",") + "%"
_comparaveis = [c for c in contracts if (c.get("preco_base") or 0) > 0]
_sem_base = [c for c in contracts if not (c.get("preco_base") or 0) > 0]
_grupos = {}
for _c in _comparaveis:
    _grupos.setdefault((_c["nipc_adjudicante"], _c["preco_base"],
                        _norm_obj(_c["objeto"])), []).append(_c)
_unidades = []
for (_nipc, _base, _obj), _v in _grupos.items():
    _contr = sum(x["preco_contratual"] for x in _v)
    _unidades.append({"n": len(_v), "base": _base, "contr": _contr,
                      "diff": _contr - _base,
                      "pct": (_contr - _base) / _base * 100,
                      "ids": [x["id"] for x in _v],
                      "proc": _v[0]["procedimento_original"],
                      "cpv": _v[0]["cpv"], "cpvd": _v[0]["cpv_descricao"],
                      "objeto": _v[0]["objeto"], "ent": _v[0]["nome_adjudicante"],
                      "url": _v[0]["url_oficial"]})
def _stats(sel):
    d = [u["diff"] for u in sel]; p = [u["pct"] for u in sel]
    return {"unidades": len(sel), "contratos": sum(u["n"] for u in sel),
            "media": _st.mean(d), "mediana": _st.median(d), "total": sum(d),
            "base_total": sum(u["base"] for u in sel),
            "contr_total": sum(u["contr"] for u in sel),
            "ponderada": sum(d) / sum(u["base"] for u in sel) * 100,
            "media_pct": _st.mean(p), "mediana_pct": _st.median(p),
            "acima": sum(x > 0.005 for x in d),
            "igual": sum(abs(x) <= 0.005 for x in d),
            "abaixo": sum(x < -0.005 for x in d)}
_aj = _stats(_unidades)
_sem_aq = _stats([u for u in _unidades if "acordo-quadro" not in u["proc"].lower()])
_so_aq = _stats([u for u in _unidades if "acordo-quadro" in u["proc"].lower()])
_bruto_d = [c["preco_contratual"] - c["preco_base"] for c in _comparaveis]
_bruto_p = [d / c["preco_base"] * 100 for d, c in zip(_bruto_d, _comparaveis)]
_lotes = [u for u in _unidades if u["n"] > 1]
_maiores = sorted(_unidades, key=lambda u: u["diff"])[:10]
def _linha_stats(rotulo, s):
    return (f"<tr><td>{_esc(rotulo)}</td><td>{s['unidades']}</td>"
            f"<td>{_eur(s['media'])}</td><td>{_eur(s['mediana'])}</td>"
            f"<td>{_eur(s['total'])}</td><td>{_pct(s['ponderada'])}</td>"
            f"<td>{_pct(s['media_pct'])}</td><td>{_pct(s['mediana_pct'])}</td>"
            f"<td>{s['acima']}/{s['igual']}/{s['abaixo']}</td></tr>")
_proc_rows = "".join(_linha_stats(p, _stats([u for u in _unidades if u["proc"] == p]))
                     for p in sorted({u["proc"] for u in _unidades}))
_cpv_rows = ""
for _cpv in sorted({u["cpv"] for u in _unidades}):
    _sel = [u for u in _unidades if u["cpv"] == _cpv]
    if len(_sel) >= 3:
        _cpv_rows += _linha_stats(f"{_cpv} {_sel[0]['cpvd']}", _stats(_sel))
_maiores_rows = "".join(
    f'<tr><td><a href="{_esc(u["url"])}" target="_blank" rel="noopener noreferrer">'
    f'{_esc(", ".join(u["ids"]))}</a></td><td>{_esc(u["ent"])}</td>'
    f'<td>{_esc(u["objeto"][:90])}</td><td>{_esc(u["proc"])}</td>'
    f'<td>{_eur(u["base"])}</td><td>{_eur(u["contr"])}</td>'
    f'<td>{_eur(u["diff"])}</td><td>{_pct(u["pct"])}</td></tr>' for u in _maiores)
_seccao_precos = (
 '<section class="card" id="comparacao-precos"><h2>💶 Comparação de preços — '
 'contratual vs referência oficial</h2>'
 '<p><strong>Metodologia honesta.</strong> A referência de mercado pública e '
 'verificável usada é o <strong>preço base do procedimento</strong> publicado '
 'oficialmente no Portal BASE/IMPIC (campo <code>precoBaseProcedimento</code>): '
 'é a estimativa/teto oficial do procedimento, <strong>não é preço de varejo</strong>. '
 'O dataset oficial extraído não traz quantidade, unidade nem preço unitário, '
 'por isso <strong>nenhum contrato deste recorte é comparável externamente</strong> '
 'com preços de varejo de forma inequívoca (produto + quantidade/unidade + fonte '
 'citável) e nenhum preço externo foi inventado. Comparar com mercado real exige '
 'o caderno de encargos (quantidades/especificações) ou catálogos oficiais '
 '(ex.: SPMS/INFARMED) contrato a contrato.</p>'
 '<p><strong>⚠️ Risco da ausência de valor unitário.</strong> Sem quantidade, '
 'unidade, especificação e preço unitário publicados, não é possível verificar '
 'se cada item foi comprado acima do preço de mercado, comparar fornecedores '
 'item a item, nem detetar redução de quantidade ou de qualidade/especificação '
 'mantendo o valor total. Um contrato abaixo do preço base pode, mesmo assim, '
 'esconder sobrepreço unitário; e um total aparentemente baixo pode resultar '
 'de menos itens entregues. É um <strong>risco de transparência e de auditoria</strong> '
 '— sinal de revisão que exige o caderno de encargos, a proposta vencedora e '
 'as faturas/entregas para confirmar —, não prova de irregularidade.</p>'
 f'<p>Recorte: {len(contracts)} contratos reais; {_aj["contratos"]} com preço base '
 f'publicado &gt; 0 e {len(_sem_base)} com preço base zero/não publicado na fonte '
 '(excluídos da média, nunca estimados). Lotes do mesmo procedimento repetem o '
 f'preço base total em cada contrato: {sum(u["n"] for u in _lotes)} contratos em '
 f'{len(_lotes)} grupos (mesma entidade + mesmo preço base + mesmo objeto) foram '
 f'colapsados, resultando em {_aj["unidades"]} unidades de comparação — sem isso '
 'a base seria contada várias vezes.</p>'
 f'<p><strong>Média de diferença (contratual − preço base oficial): '
 f'{_eur(_aj["media"])} por unidade</strong>; mediana {_eur(_aj["mediana"])}; '
 f'total {_eur(_aj["total"])} sobre base total de {_eur(_aj["base_total"])} '
 f'(diferença ponderada {_pct(_aj["ponderada"])}); % médio {_pct(_aj["media_pct"])}, '
 f'% mediano {_pct(_aj["mediana_pct"])}. Acima/igual/abaixo da base: '
 f'{_aj["acima"]}/{_aj["igual"]}/{_aj["abaixo"]} unidades — nenhum contrato acima '
 'do preço base neste recorte, o que é esperado quando a base funciona como teto '
 'e <strong>não prova poupança nem regularidade</strong>.</p>'
 f'<p><strong>A média é distorcida pelos acordos-quadro</strong> (base tende a ser '
 'teto/estimativa global do acordo e a adjudicação é parcial): '
 f'só acordo-quadro, {_so_aq["unidades"]} unidades, média {_eur(_so_aq["media"])}, '
 f'mediana {_eur(_so_aq["mediana"])}, ponderada {_pct(_so_aq["ponderada"])}; '
 f'<strong>sem acordo-quadro, {_sem_aq["unidades"]} unidades, média '
 f'{_eur(_sem_aq["media"])}, mediana {_eur(_sem_aq["mediana"])}, ponderada '
 f'{_pct(_sem_aq["ponderada"])}, % mediano {_pct(_sem_aq["mediana_pct"])}</strong>. '
 'Desconto aparente face à base é sinal de revisão da estimativa, nunca prova de '
 'irregularidade, sobrepreço ou poupança.</p>'
 f'<p class="mut">Transparência (sem colapsar lotes, por contrato): '
 f'{len(_comparaveis)} contratos, média {_eur(_st.mean(_bruto_d))}, '
 f'mediana {_eur(_st.median(_bruto_d))}, total {_eur(sum(_bruto_d))}, '
 f'% médio {_pct(_st.mean(_bruto_p))}, % mediano {_pct(_st.median(_bruto_p))}, '
 f'acima/igual/abaixo {sum(x > 0.005 for x in _bruto_d)}/'
 f'{sum(abs(x) <= 0.005 for x in _bruto_d)}/{sum(x < -0.005 for x in _bruto_d)}. '
 'Esta leitura bruta duplica a base nos lotes e não é a média principal.</p>'
 '<h3>Por procedimento (unidades colapsadas)</h3><div class="card scroll"><table>'
 '<tr><th>Procedimento</th><th>Unidades</th><th>Média €</th><th>Mediana €</th>'
 '<th>Total €</th><th>Ponderada</th><th>% médio</th><th>% mediano</th>'
 '<th>Acima/igual/abaixo</th></tr>' + _proc_rows + '</table></div>'
 '<h3>Por CPV (só categorias com ≥3 unidades)</h3><div class="card scroll"><table>'
 '<tr><th>CPV</th><th>Unidades</th><th>Média €</th><th>Mediana €</th>'
 '<th>Total €</th><th>Ponderada</th><th>% médio</th><th>% mediano</th>'
 '<th>Acima/igual/abaixo</th></tr>' + _cpv_rows + '</table></div>'
 '<p>Pares comparáveis por objeto/CPV: os grupos colapsados acima são os únicos '
 'pares com objeto, CPV, entidade e preço base idênticos (lotes do mesmo '
 'procedimento). Os valores por lote não são preço unitário — sem quantidades, '
 'comparar totais entre fornecedores/lotes não mede preço de mercado.</p>'
 '<h3>Maiores desvios face ao preço base (sinal de revisão da estimativa)</h3>'
 '<div class="card scroll"><table><tr><th>Contrato(s) oficial</th><th>Entidade</th>'
 '<th>Objeto</th><th>Procedimento</th><th>Preço base</th><th>Contratual</th>'
 '<th>Diferença</th><th>%</th></tr>' + _maiores_rows + '</table></div>'
 '<p class="mut">Fontes: Portal BASE/IMPIC via dados.gov.pt '
 '(https://dados.gov.pt/pt/datasets/66d72d488ca4b7cb2de28712/) e documento oficial '
 'de cada contrato (link na tabela). Só RGPD; nenhum identificador fiscal pessoal. '
 'Relatório completo: docs/comparacao-precos.md.</p></section>\n')
html = html_path.read_text(encoding="utf-8")
html = re.sub(r'<section class="card" id="comparacao-precos">.*?</section>\n', '',
              html, flags=re.S)
html = html.replace('<section class="card" id="alertaDetalhe"',
                    _seccao_precos + '<section class="card" id="alertaDetalhe"', 1)
html_path.write_text(html, encoding="utf-8")

# Relatório curto versionado com os mesmos números (gerado, idempotente)
def _md_stats(rotulo, s):
    return (f"| {rotulo} | {s['unidades']} | {_eur(s['media'])} | {_eur(s['mediana'])} "
            f"| {_eur(s['total'])} | {_pct(s['ponderada'])} | {_pct(s['media_pct'])} "
            f"| {_pct(s['mediana_pct'])} | {s['acima']}/{s['igual']}/{s['abaixo']} |")
_rel = f"""# Comparação de preços — contratual vs referência oficial (homologação)

Gerado por `tools/build_panel.py` a partir de `data/real/contracts.json`
(Portal BASE/IMPIC via dados.gov.pt, recorte real oficial de {len(contracts)}
contratos). Homologação, sem publicação. Alerta é sinal de revisão, nunca
prova de irregularidade, sobrepreço ou poupança. Só RGPD; nenhum
identificador fiscal pessoal; estes dados são públicos e apenas
correlacionamos dados públicos oficiais.

## Metodologia honesta

- Referência de mercado pública e verificável: **preço base do procedimento**
  (campo oficial `precoBaseProcedimento`), estimativa/teto oficial do
  procedimento — **não é preço de varejo**.
- O dataset extraído não traz quantidade, unidade nem preço unitário:
  **nenhum contrato do recorte é comparável externamente** com varejo de
  forma inequívoca (produto + quantidade/unidade + fonte citável); nenhum
  preço externo foi inventado. Mercado real exige caderno de encargos
  (quantidades/especificações) ou catálogos oficiais (SPMS/INFARMED)
  contrato a contrato.
- {len(_sem_base)} contratos com preço base zero/não publicado na fonte foram
  excluídos da média (nunca estimados): {", ".join(c["id"] for c in _sem_base)}.
- Lotes do mesmo procedimento repetem o preço base total em cada contrato:
  {sum(u["n"] for u in _lotes)} contratos em {len(_lotes)} grupos (mesma
  entidade + mesmo preço base + mesmo objeto normalizado) colapsados em
  {_aj["unidades"]} unidades (soma contratual vs base uma única vez).
  Pares por objeto/CPV são esses lotes; valor por lote não é preço unitário.

## Resultado principal (unidades colapsadas)

**Média de diferença (contratual − preço base oficial): {_eur(_aj["media"])}
por unidade**; mediana {_eur(_aj["mediana"])}; total {_eur(_aj["total"])}
sobre base total {_eur(_aj["base_total"])} (ponderada {_pct(_aj["ponderada"])});
% médio {_pct(_aj["media_pct"])}, % mediano {_pct(_aj["mediana_pct"])};
acima/igual/abaixo {_aj["acima"]}/{_aj["igual"]}/{_aj["abaixo"]} — nenhum
acima da base, esperado se a base é teto; não prova poupança nem regularidade.

A média é distorcida pelos acordos-quadro (base = teto/estimativa global,
adjudicação parcial). Sem acordo-quadro: média {_eur(_sem_aq["media"])},
mediana {_eur(_sem_aq["mediana"])}, ponderada {_pct(_sem_aq["ponderada"])}.
Só acordo-quadro: média {_eur(_so_aq["media"])}, mediana
{_eur(_so_aq["mediana"])}, ponderada {_pct(_so_aq["ponderada"])}.

Leitura bruta por contrato (duplica base nos lotes, só transparência):
{len(_comparaveis)} contratos, média {_eur(_st.mean(_bruto_d))}, mediana
{_eur(_st.median(_bruto_d))}, total {_eur(sum(_bruto_d))}, % médio
{_pct(_st.mean(_bruto_p))}, % mediano {_pct(_st.median(_bruto_p))}.

## Por procedimento

| Procedimento | Unidades | Média | Mediana | Total | Ponderada | % médio | % mediano | Acima/igual/abaixo |
|---|---:|---:|---:|---:|---:|---:|---:|---|
"""
for _p in sorted({u["proc"] for u in _unidades}):
    _rel += _md_stats(_p, _stats([u for u in _unidades if u["proc"] == _p])) + "\n"
_rel += """
## Por CPV (≥3 unidades)

| CPV | Unidades | Média | Mediana | Total | Ponderada | % médio | % mediano | Acima/igual/abaixo |
|---|---:|---:|---:|---:|---:|---:|---:|---|
"""
for _cpv in sorted({u["cpv"] for u in _unidades}):
    _sel = [u for u in _unidades if u["cpv"] == _cpv]
    if len(_sel) >= 3:
        _rel += _md_stats(f"{_cpv} {_sel[0]['cpvd']}", _stats(_sel)) + "\n"
_rel += """
## Maiores desvios face ao preço base (revisar a estimativa, não imputar conduta)

| Contrato(s) | Entidade | Objeto | Procedimento | Preço base | Contratual | Diferença | % | Fonte oficial |
|---|---|---|---|---:|---:|---:|---:|---|
"""
for _u in _maiores:
    _rel += (f"| {', '.join(_u['ids'])} | {_u['ent']} | {_u['objeto'][:90]} "
             f"| {_u['proc']} | {_eur(_u['base'])} | {_eur(_u['contr'])} "
             f"| {_eur(_u['diff'])} | {_pct(_u['pct'])} | {_u['url']} |\n")
_rel += """
## Limitações

- Preço base é estimativa/teto do procedimento, não preço de mercado/varejo;
  desconto face à base não é poupança provada e ausência de desconto não é
  sobrepreço provado.
- Sem quantidades/unidades/especificações não há preço unitário comparável;
  objetos genéricos ("VARIOS", "Produtos de limpeza") impedem pareamento
  externo inequívoco neste recorte.
- **Risco da ausência de valor unitário:** sem quantidade, unidade,
  especificação e preço unitário publicados, não é possível verificar se
  cada item foi comprado acima do preço de mercado, comparar fornecedores
  item a item, nem detetar redução de quantidade ou de
  qualidade/especificação mantendo o valor total. Um contrato abaixo do
  preço base pode, mesmo assim, esconder sobrepreço unitário; e um total
  aparentemente baixo pode resultar de menos itens entregues. É um risco
  de transparência e de auditoria — sinal de revisão que exige caderno de
  encargos, proposta vencedora e faturas/entregas para confirmar —, não
  prova de irregularidade.
- Colapso de lotes usa proxy (entidade + base + objeto idênticos), pois o
  recorte não traz ID de procedimento; lotes com objeto ligeiramente
  diferente (ex.: eletricidade BTN/BTE/MT com a mesma base) não foram
  colapsados, por conservadorismo — a média principal pode ainda conter
  alguma duplicação de base nesses casos.
- Recorte parcial (120 contratos), não a base completa do Portal BASE.
- Licença proprietária de Geovane Oliveira; contacto/remoção RGPD pelas
  Issues de geovanidps/lupa-pt.
"""
(ROOT / "docs/comparacao-precos.md").write_text(_rel, encoding="utf-8")
print(f"comparacao precos: unidades={_aj['unidades']} media={_aj['media']:.2f} "
      f"mediana={_aj['mediana']:.2f} total={_aj['total']:.2f} "
      f"acima/igual/abaixo={_aj['acima']}/{_aj['igual']}/{_aj['abaixo']} "
      f"sem_base={len(_sem_base)}")
