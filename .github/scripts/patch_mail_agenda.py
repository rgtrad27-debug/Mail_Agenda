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
if 'case "accounts.sync"' not in s:
    if anchor not in s:
        raise SystemExit("Ponto de integração accounts.notify não encontrado.")
    s = s.replace(anchor, addition, 1)

settings_anchor = '''                        .put("batteryOk", pm.isIgnoringBatteryOptimizations(ctx.getPackageName()));'''
settings_add = '''                        .put("batteryOk", pm.isIgnoringBatteryOptimizations(ctx.getPackageName()))
                        .put("biometricEnabled", prefs().getBoolean("biometric_enabled", false))
                        .put("biometricAvailable", androidx.biometric.BiometricManager.from(ctx).canAuthenticate(
                                androidx.biometric.BiometricManager.Authenticators.BIOMETRIC_STRONG |
                                androidx.biometric.BiometricManager.Authenticators.DEVICE_CREDENTIAL) == androidx.biometric.BiometricManager.BIOMETRIC_SUCCESS);'''
if 'biometricAvailable' not in s:
    if settings_anchor not in s:
        raise SystemExit("Ponto settings.get não encontrado.")
    s = s.replace(settings_anchor, settings_add, 1)
biometric_case = '''            case "security.biometric.set": {
                boolean enabled = a.getBoolean("enabled");
                int availability = androidx.biometric.BiometricManager.from(ctx).canAuthenticate(
                        androidx.biometric.BiometricManager.Authenticators.BIOMETRIC_STRONG |
                        androidx.biometric.BiometricManager.Authenticators.DEVICE_CREDENTIAL);
                if (enabled && availability != androidx.biometric.BiometricManager.BIOMETRIC_SUCCESS)
                    throw new Exception("Este aparelho não possui biometria ou bloqueio de tela compatível configurado.");
                prefs().edit().putBoolean("biometric_enabled", enabled).apply();
                MainActivity.setBiometricEnabled(enabled);
                return true;
            }
'''
if 'case "security.biometric.set"' not in s:
    s = s.replace('            case "settings.set": {', biometric_case + '            case "settings.set": {', 1)
bridge.write_text(s, encoding="utf-8")

old_card = '''    +(a.error?'<div class="err">Problema: '+esc(a.error)+'</div>':'<div class="muted ok" style="margin-top:6px">'+(a.lastSync?'Última verificação: '+new Date(a.lastSync).toLocaleTimeString('pt-BR',{hour:'2-digit',minute:'2-digit'}):'Aguardando primeira verificação')+'</div>')+'</div>'});'''
new_card = '''    +(a.error?'<div class="err">Problema: '+esc(a.error)+'</div>':'<div class="muted ok" style="margin-top:6px">'+(a.lastSync?'Última verificação: '+new Date(a.lastSync).toLocaleString('pt-BR'):'Aguardando primeira verificação')+'</div>')
    +'<button class="btn ghost sm" style="margin-top:10px" onclick="syncAccount('+a.id+',this)">Sincronizar esta conta</button></div>'});'''
if 'async function syncAccount' not in h:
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
if 'async function syncAccount' not in h:
    if old_fn not in h:
        raise SystemExit("Função accNotify não encontrada.")
    h = h.replace(old_fn, new_fn, 1)

old_pw = '<div id="a_pw"><label>Senha de app</label><input id="a_s" type="password" autocomplete="off"></div>'
new_pw = '''<div id="a_pw"><label>Senha de app</label><div class="password-wrap"><input id="a_s" type="password" autocomplete="off"><button type="button" class="password-eye" onclick="togglePassword()" aria-label="Mostrar senha" aria-pressed="false"><svg viewBox="0 0 24 24"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/></svg></button></div></div>'''
if 'class="password-eye"' not in h:
    if old_pw not in h:
        raise SystemExit("Campo de senha não encontrado.")
    h = h.replace(old_pw, new_pw, 1)
if 'function togglePassword()' not in h:
    h = h.replace('function provChange(){', '''function togglePassword(){const input=$('#a_s'),button=document.querySelector('.password-eye');if(!input||!button)return;const show=input.type==='password';input.type=show?'text':'password';button.setAttribute('aria-label',show?'Ocultar senha':'Mostrar senha');button.setAttribute('aria-pressed',String(show));}
function provChange(){''', 1)

calendar_css = '''
/* Agenda renovada: calendário em cartão, seleção clara e compromissos destacados. */
.mhead{padding:12px 14px 10px;background:linear-gradient(135deg,var(--panel),var(--soft));border-radius:18px 18px 0 0;margin:8px 12px 0}
.mhead b{font-size:19px;letter-spacing:-.35px;text-transform:capitalize}
.mhead .icon-btn{background:var(--panel);box-shadow:0 2px 8px rgba(0,0,0,.07);margin-left:4px}
.grid{margin:0 12px;padding:8px 8px 12px;background:var(--panel);border:0;border-radius:0 0 18px 18px;box-shadow:0 5px 18px rgba(20,35,25,.07)}
.dow{font-weight:700;padding:8px 0 10px}
.cell{height:48px;margin:2px;border-radius:14px;gap:2px;transition:background .15s,transform .15s}
.cell:active{transform:scale(.94)}
.cell.sel{outline:0;background:var(--accent);color:var(--on-accent);font-weight:700;box-shadow:0 3px 9px rgba(31,79,216,.22)}
.cell.sel .dot{background:currentColor}
.cell.today:not(.sel) .n{background:var(--soft);color:var(--accent);font-weight:800;border:1px solid var(--accent)}
.cell .n{width:29px;height:29px;border-radius:50%;font-size:14px}
.cell .dot{width:5px;height:5px}
.cell.has:not(.sel) .dot{background:var(--ok)}
.sec{padding:20px 16px 9px;font-size:14px;color:var(--ink);letter-spacing:-.1px}
.ev{margin:0 12px 8px;border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:13px;box-shadow:0 2px 8px rgba(20,35,25,.045)}
.ev .t{font-weight:700;color:var(--accent)}
.fab{border-radius:18px;box-shadow:0 7px 18px rgba(31,79,216,.28)}
.password-wrap{position:relative;display:flex;align-items:center}
.sheet .password-wrap input{padding-right:52px}
.password-eye{position:absolute;right:5px;width:42px;height:40px;border:0;border-radius:9px;background:transparent;color:var(--mute);display:grid;place-items:center}
.password-eye svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
'''
if 'Agenda renovada:' not in h:
    h = h.replace('</style>', calendar_css + '\n</style>', 1)
old_head = '''  let h='<div class="mhead"><b>'+cap(cur.toLocaleDateString('pt-BR',{month:'long',year:'numeric'}).replace(' de ',' '))+'</b><button class="icon-btn" onclick="moveMonth(-1)" aria-label="Mês anterior">'''
new_head = '''  let h='<div class="mhead"><b>'+cap(cur.toLocaleDateString('pt-BR',{month:'long',year:'numeric'}).replace(' de ',' '))+'</b><button class="btn ghost sm" onclick="goToday()" style="margin-left:4px">Hoje</button><button class="icon-btn" onclick="moveMonth(-1)" aria-label="Mês anterior">'''
if 'onclick="goToday()"' not in h:
    if old_head not in h:
        raise SystemExit("Cabeçalho do calendário não encontrado.")
    h = h.replace(old_head, new_head, 1)
if 'function goToday()' not in h:
    h = h.replace('function moveMonth(n){', "function goToday(){selDay=ymd(new Date());cur=new Date();renderAgenda()}\nfunction moveMonth(n){", 1)

old_settings = '''  +'<div class="card"><h3>Notificações</h3>'''
biometric_card = '''  +'<div class="card"><div class="line"><div><h3>Desbloqueio biométrico</h3><div class="muted">Solicita impressão digital, reconhecimento facial ou a credencial de bloqueio do aparelho ao voltar ao aplicativo.</div></div><label class="sw"><input type="checkbox" '+(s.biometricEnabled?'checked':'')+' '+(s.biometricAvailable?'':'disabled')+' onchange="setBiometric(this.checked)"><span></span></label></div><div class="muted" style="margin-top:8px">'+(s.biometricAvailable?'Disponível neste aparelho.':'Configure uma biometria ou bloqueio de tela compatível nas configurações do Android.')+'</div></div>'
  +'<div class="card"><h3>Notificações</h3>'''
if 'Desbloqueio biométrico' not in h:
    if old_settings not in h:
        raise SystemExit("Área de configurações não encontrada.")
    h = h.replace(old_settings, biometric_card, 1)
if 'async function setBiometric(' not in h:
    h = h.replace('async function setRealtime(on){', "async function setBiometric(on){try{await api('security.biometric.set',{enabled:on});settings.biometricEnabled=on;toast(on?'Proteção biométrica ativada':'Proteção biométrica desativada')}catch(e){toast(e.message);loadSettings()}}\nasync function setRealtime(on){", 1)
html.write_text(h, encoding="utf-8")

gradle = Path("app/build.gradle")
g = gradle.read_text(encoding="utf-8")
if "androidx.biometric:biometric" not in g:
    g = g.replace("dependencies {", "dependencies {\n    implementation 'androidx.biometric:biometric:1.1.0'")
gradle.write_text(g, encoding="utf-8")

main = root / "java/br/com/mailagenda/MainActivity.java"
m = main.read_text(encoding="utf-8")
if 'BiometricPrompt' not in m:
    m = m.replace('import android.widget.FrameLayout;', '''import android.widget.FrameLayout;
import androidx.biometric.BiometricManager;
import androidx.biometric.BiometricPrompt;
import androidx.core.content.ContextCompat;''')
    m = m.replace('    private String pendingOpen = null;', '''    private String pendingOpen = null;
    private boolean biometricInProgress = false;
    private boolean biometricAuthenticated = false;''')
    m = m.replace('''        current = this;
        emit("mail");''', '''        current = this;
        if (Secrets.settings(this).getBoolean("biometric_enabled", false) && !biometricAuthenticated) authenticateBiometric();
        emit("mail");''')
    m = m.replace('''        if (current == this) current = null;
        super.onPause();''', '''        if (current == this) current = null;
        biometricAuthenticated = false;
        super.onPause();''')
    insert = '''
    static void setBiometricEnabled(boolean enabled) {
        MainActivity m = current;
        if (m != null) Secrets.settings(m).edit().putBoolean("biometric_enabled", enabled).apply();
    }

    private void authenticateBiometric() {
        if (biometricInProgress || isFinishing()) return;
        int authenticators = BiometricManager.Authenticators.BIOMETRIC_STRONG | BiometricManager.Authenticators.DEVICE_CREDENTIAL;
        if (BiometricManager.from(this).canAuthenticate(authenticators) != BiometricManager.BIOMETRIC_SUCCESS) return;
        biometricInProgress = true;
        BiometricPrompt prompt = new BiometricPrompt(this, ContextCompat.getMainExecutor(this), new BiometricPrompt.AuthenticationCallback() {
            @Override public void onAuthenticationSucceeded(BiometricPrompt.AuthenticationResult result) {
                biometricInProgress = false;
                biometricAuthenticated = true;
            }
            @Override public void onAuthenticationError(int code, CharSequence message) {
                biometricInProgress = false;
                if (code == BiometricPrompt.ERROR_NEGATIVE_BUTTON || code == BiometricPrompt.ERROR_USER_CANCELED || code == BiometricPrompt.ERROR_CANCELED) finish();
            }
        });
        BiometricPrompt.PromptInfo info = new BiometricPrompt.PromptInfo.Builder()
                .setTitle("Desbloquear RG Mail Agenda")
                .setSubtitle("Confirme sua identidade para continuar")
                .setAllowedAuthenticators(authenticators)
                .build();
        prompt.authenticate(info);
    }
'''
    m = m.replace('    @Override\n    protected void onDestroy()', insert + '\n    @Override\n    protected void onDestroy()', 1)

# BiometricPrompt from AndroidX requires FragmentActivity rather than plain Activity.
if "import androidx.fragment.app.FragmentActivity;" not in m:
    m = m.replace("import androidx.core.content.ContextCompat;", "import androidx.core.content.ContextCompat;" + chr(10) + "import androidx.fragment.app.FragmentActivity;")
if "extends FragmentActivity" not in m:
    m = m.replace("extends Activity", "extends FragmentActivity")
main.write_text(m, encoding="utf-8")
