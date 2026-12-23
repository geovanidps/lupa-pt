"""Extrai recorte real pequeno e verificável de fontes oficiais.
Contratos: ficheiro anual IMPIC/Portal BASE em dados.gov.pt (zip local).
Nomeações: tabelas oficiais de vários gabinetes/ministérios do XXV Governo
em portugal.gov.pt (consulta 22/12/2026), primeiras 12 linhas do gabinete
do ministro/Primeiro-Ministro em cada página, na ordem oficial.
Nenhum identificador fiscal pessoal é recolhido ou exibido.
Só fornecedores pessoa coletiva (NIPC iniciado por 5); sem pessoas singulares.
"""
import html as _html, json, re, urllib.request, zipfile, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DATASET="https://dados.gov.pt/pt/datasets/66d72d488ca4b7cb2de28712/"
APPT_PAGES=[
 ("Gabinete do Primeiro-Ministro","https://portugal.gov.pt/gc25/governo/nomeacoes/primeiro-ministro"),
 ("Gabinete do Ministro da Educação, Ciência e Inovação","https://portugal.gov.pt/gc25/governo/nomeacoes/educacao-ciencia-e-inovacao"),
 ("Gabinete do Ministro de Estado e de Negócios Estrangeiros","https://portugal.gov.pt/gc25/governo/nomeacoes/negocios-estrangeiros"),
 ("Gabinete do Ministro da Presidência","https://portugal.gov.pt/gc25/governo/nomeacoes/presidencia"),
 ("Gabinete do Ministro da Administração Interna","https://portugal.gov.pt/gc25/governo/nomeacoes/ministro-da-administracao-interna"),
 ("Gabinete do Ministro da Defesa Nacional","https://portugal.gov.pt/gc25/governo/nomeacoes/ministro-da-defesa-nacional"),
 ("Gabinete da Ministra do Ambiente e Energia","https://portugal.gov.pt/gc25/governo/nomeacoes/ambiente-e-energia"),
 ("Gabinete da Ministra da Justiça","https://portugal.gov.pt/gc25/governo/nomeacoes/ministra-da-justica"),
 ("Gabinete do Ministro das Infraestruturas e Habitação","https://portugal.gov.pt/gc25/governo/nomeacoes/infraestruturas-e-habitacao")]
APPT_CAP=12  # primeiras linhas da tabela oficial do gabinete, ordem da pagina
ENT="506361438"  # IPO Coimbra, EPE
SUP="508107997"  # Generis, para correlação entre entidades pelo mesmo NIPC

def stream(path):
    dec=json.JSONDecoder(); buf=""
    with zipfile.ZipFile(path) as z:
        name=z.namelist()[0]
        with z.open(name) as f:
            while True:
                chunk=f.read(1<<20).decode("utf-8","ignore")
                if not chunk: break
                buf+=chunk
                while True:
                    s=buf.lstrip(" \n\r\t,[]")
                    if not s.startswith("{"): buf=s; break
                    try: obj,end=dec.raw_decode(s)
                    except json.JSONDecodeError: buf=s; break
                    buf=s[end:]; yield obj

def ent(r,k):
    a=(r.get(k) or [{}])[0]; return a.get("nifEntContrato",""),a.get("descEntContrato","")

PROC={"Ajuste Direto Regime Geral":"ajuste_direto","Consulta Prévia":"consulta_previa",
"Concurso público":"concurso_publico"}
def proc(p):
    if p in PROC: return PROC[p]
    if "acordo-quadro" in p: return "acordo_quadro"
    return p.lower().replace(" ","_")

def norm(r):
    a,an=ent(r,"adjudicante"); b,bn=ent(r,"adjudicatarios")
    cpv=(r.get("CPV") or [{}])[0]
    return {"id":str(r["idcontrato"]),"nipc_adjudicante":a,"nome_adjudicante":an,
    "nipc_adjudicatario":b,"nome_adjudicatario":bn,
    "procedimento":proc(r.get("tipoprocedimento","")),"procedimento_original":r.get("tipoprocedimento",""),
    "objeto":(r.get("objectoContrato") or r.get("descContrato") or "").strip(),
    "preco_base":r.get("precoBaseProcedimento"),"preco_contratual":r.get("precoContratual"),
    "prazo_dias":r.get("prazoExecucao"),"data_celebracao":r.get("dataCelebracaoContrato"),
    "data_publicacao":r.get("dataPublicacao"),"cpv":cpv.get("cpvID",""),
    "cpv_descricao":cpv.get("cpvdescricao",""),"fundamentacao":r.get("fundamentacao",""),
    "local_execucao":r.get("localExecucao") or [],"preco_total_efetivo":r.get("PrecoTotalEfetivo"),
    "estado_contrato":r.get("estadoContrato",""),"modificacoes":[],
    "modificacoes_nota":"Sem modificações no registo de contratos extraído; confirmar no dataset oficial de modificações contratuais.",
    "url_oficial":f"https://www.base.gov.pt/Base4/pt/detalhe/?type=contratos&id={r['idcontrato']}",
    "fonte_dataset":DATASET,"origem":"real_oficial"}

def main(zip_path):
    quotas={"ajuste_direto":20,"consulta_previa":8,"concurso_publico":8,"acordo_quadro":12}
    got={k:0 for k in quotas}; contracts=[]; seen=set(); other=[]
    for r in stream(zip_path):
        a,_=ent(r,"adjudicante"); b,_=ent(r,"adjudicatarios")
        if not b.startswith("5") or not r.get("dataCelebracaoContrato"): continue
        p=proc(r.get("tipoprocedimento",""))
        if a==ENT and p in quotas and got[p]<quotas[p] and r["idcontrato"] not in seen:
            contracts.append(norm(r)); seen.add(r["idcontrato"]); got[p]+=1
        elif b==SUP and a!=ENT and len(other)<24 and r["idcontrato"] not in seen:
            # correlação terceira apenas pelo mesmo NIPC oficial do fornecedor
            if sum(1 for x in other if x["nipc_adjudicante"]==a)<6:
                other.append(norm(r)); seen.add(r["idcontrato"])
        if all(got[k]>=quotas[k] for k in quotas) and len(other)>=24: break
    contracts=(contracts+other)
    contracts.sort(key=lambda c:(c["data_celebracao"],c["id"]))
    appts=[]
    for gabinete,url in APPT_PAGES:
        req=urllib.request.Request(url,headers={"User-Agent":"lupa-pt homologacao: leitura de dados publicos oficiais"})
        page=urllib.request.urlopen(req,timeout=30).read().decode("utf-8","ignore")
        # primeira tabela apos o titulo do gabinete (sem os dados embutidos escapados)
        idx=page.find(gabinete)
        assert idx>=0, (gabinete,url)
        rows_html=re.findall(r"<tr[^>]*>(.*?)</tr>",page[idx:],re.S|re.I)
        got=0
        for rh in rows_html:
            cells=[_html.unescape(re.sub(r"<[^>]+>"," ",c)).replace("\xa0"," ").strip()
                   for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>",rh,re.S|re.I)]
            cells=[re.sub(r"\s+"," ",c) for c in cells]
            if len(cells)!=6 or cells[0]=="Função" or not re.fullmatch(r"\d{4}-\d{2}-\d{2}",cells[4]):
                if got: break
                continue
            def eur(s):
                s=s.replace("€","").replace(" ","").replace(".","").replace(",",".").strip()
                return float(s) if re.fullmatch(r"\d+(\.\d+)?",s) else None
            nome=re.sub(r"\s*\(1\)$","",cells[1]).strip()
            appts.append({"nome_completo":nome,"cargo":cells[0],"gabinete_ou_orgao":gabinete,
              "tipo_ato":"nomeacao","data_efeitos":cells[4],"diploma_referencia":cells[5],
              "url_fonte":url,"rendimento_bruto_eur":eur(cells[2]),
              "rendimento_liquido_eur":eur(cells[3]),
              "rendimento_nota":("Rendimento bruto/líquido publicado oficialmente na página de nomeações "
                "(valores de referência da página, consulta 22/12/2026)." if eur(cells[2]) is not None
                else "Rendimento não publicado na fonte para esta linha (travessão na página oficial)."),
              "origem":"real_oficial"})
            got+=1
            if got>=APPT_CAP: break
        assert got>0,(gabinete,url)
        print(f"nomeacoes {gabinete}: {got}")
    out=ROOT/"data/real"; out.mkdir(parents=True,exist_ok=True)
    (out/"contracts.json").write_text(json.dumps(contracts,ensure_ascii=False,indent=2),encoding="utf-8")
    (out/"appointments.json").write_text(json.dumps(appts,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"contratos={len(contracts)} quotas={got} correlacao_mesmo_nipc={len(other)} nomeacoes={len(appts)}")

if __name__=="__main__":
    main(sys.argv[1] if len(sys.argv)>1 else "/tmp/contratos2026.zip")
