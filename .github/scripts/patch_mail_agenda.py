from pathlib import Path

root = Path("app/src/main")
strings = root / "res/values/strings.xml"
strings.write_text(strings.read_text(encoding="utf-8").replace(">Mail Agenda<", ">RG Mail Agenda<"), encoding="utf-8")

html = root / "assets/index.html"
h = html.read_text(encoding="utf-8")
h = h.replace("<title>MailAgenda</title>", "<title>RG Mail Agenda</title>")

bridge = root / "java/br/com/mailagenda/Bridge.java"
s = bridge.read_text(encoding="utf-8")
anchor = '''            case "accounts.notify":
                db.setNotify(a.getLong("id"), a.getBoolean("notify"));
                return true;'''
addition = '''            case "accounts.sync": {
                long id = a.getLong("id");
                if (db.account(id) == null) throw new Exception("Conta não encontrada.");
                try {
                    int novos = MailClient.syncOnce(ctx, id);
                    MainActivity.emit("mail");
                    return new JSONObject().put("novos", novos);
                } catch (Exception e) {
                    db.setError(id, String.valueOf(e.getMessage()));
                    throw e;
                }
            }
            case "accounts.notify":
                db.setNotify(a.getLong("id"), a.getBoolean("notify"));
                return true;'''
if anchor not in s:
    raise SystemExit("Ponto de integração accounts.notify não encontrado.")
bridge.write_text(s.replace(anchor, addition, 1), encoding="utf-8")

old_card = '''    +(a.error?'<div class="err">Problema: '+esc(a.error)+'</div>':'<div class="muted ok" style="margin-top:6px">'+(a.lastSync?'Última verificação: '+new Date(a.lastSync).toLocaleTimeString('pt-BR',{hour:'2-digit',minute:'2-digit'}):'Aguardando primeira verificação')+'</div>')+'</div>'});'''
new_card = '''    +(a.error?'<div class="err">Problema: '+esc(a.error)+'</div>':'<div class="muted ok" style="margin-top:6px">'+(a.lastSync?'Última verificação: '+new Date(a.lastSync).toLocaleString('pt-BR'):'Aguardando primeira verificação')+'</div>')
    +'<button class="btn ghost sm" style="margin-top:10px" onclick="syncAccount('+a.id+',this)">Sincronizar esta conta</button></div>'});'''
if old_card not in h:
    raise SystemExit("Cartão da conta não encontrado.")
h = h.replace(old_card, new_card, 1)

old_fn = """async function accNotify(id,on){try{await api('accounts.notify',{id,notify:on});loadAccounts()}catch(e){toast(e.message)}}"""
new_fn = """async function syncAccount(id,btn){
  if(btn){btn.disabled=true;btn.textContent='Sincronizando…'}
  try{
    const r=await api('accounts.sync',{id});
    toast(r.novos?r.novos+' nova(s) mensagem(ns) nesta conta':'Conta atualizada');
    await loadAccounts();await loadMail();
  }catch(e){toast('Falha na sincronização: '+e.message);await loadAccounts()}
  finally{if(btn&&btn.isConnected){btn.disabled=false;btn.textContent='Sincronizar esta conta'}}
}
async function accNotify(id,on){try{await api('accounts.notify',{id,notify:on});loadAccounts()}catch(e){toast(e.message)}}"""
if old_fn not in h:
    raise SystemExit("Função accNotify não encontrada.")
html.write_text(h.replace(old_fn, new_fn, 1), encoding="utf-8")
