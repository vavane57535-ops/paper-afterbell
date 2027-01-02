//! Branché directement sur le Discord ouvert sur ce PC : sait qui est dans ton appel, même en MP et en groupe (les bots ne peuvent pas y entrer).
//! Sans autorisation, il sert seulement à savoir qui tu es. Avec ton accord (fenêtre de Discord), il reçoit la liste des gens et qui parle.

use crate::{salon::{Appel, Membre, Partage, Source}, systeme};
use serde_json::{json, Value};
use std::{collections::{HashMap, VecDeque}, sync::{atomic::Ordering::Relaxed, Arc}, time::Duration};
use tokio::io::{AsyncRead, AsyncReadExt, AsyncWrite, AsyncWriteExt};

trait Tuyau: AsyncRead + AsyncWrite + Unpin + Send {}
impl<T: AsyncRead + AsyncWrite + Unpin + Send> Tuyau for T {}

const DROITS: [&str; 3] = ["identify", "rpc", "rpc.voice.read"];
const RETOURS: [&str; 2] = ["http://127.0.0.1", "http://localhost"];
fn api() -> String { std::env::var("GRANDRAID_API").unwrap_or_else(|_| "https://discord.com/api/v10".into()) }

/// Le tuyau de Discord, et le numéro du programme qui est au bout.
async fn ouvre() -> Option<(Box<dyn Tuyau>, u32)> {
    #[cfg(windows)]
    for i in 0..10 {
        use std::os::windows::io::AsRawHandle;
        if let Ok(t) = tokio::net::windows::named_pipe::ClientOptions::new().open(format!(r"\\.\pipe\discord-ipc-{i}")) { let pid = systeme::au_bout(t.as_raw_handle()); return Some((Box::new(t), pid)) }
    }
    #[cfg(unix)]
    for i in 0..10 {
        let d = std::env::var("XDG_RUNTIME_DIR").unwrap_or("/tmp".into());
        if let Ok(t) = tokio::net::UnixStream::connect(format!("{d}/discord-ipc-{i}")).await { return Some((Box::new(t), 0)) }
    }
    None
}

/// Numéro de l'application Discord, écrit au début du jeton du bot (ce n'est pas un secret).
pub fn application(jeton: &str) -> Option<String> {
    let (mut v, mut n, mut o) = (0u32, 0, vec![]);
    for c in jeton.split('.').next()?.bytes() {
        let k = match c { b'A'..=b'Z' => c - b'A', b'a'..=b'z' => c - b'a' + 26, b'0'..=b'9' => c - b'0' + 52, b'+' | b'-' => 62, b'/' | b'_' => 63, b'=' => break, _ => return None };
        v = v << 6 | k as u32; n += 6;
        if n >= 8 { n -= 8; o.push((v >> n) as u8); v &= (1 << n) - 1 }
    }
    String::from_utf8(o).ok().filter(|s| (15..=22).contains(&s.len()) && s.bytes().all(|b| b.is_ascii_digit()))
}

#[derive(Debug)]
enum Rate { Coupe, Refus(i64, String) }
struct Ligne { t: Box<dyn Tuyau>, recu: Vec<u8>, attente: VecDeque<Value>, n: u64 }
impl Ligne {
    async fn ecrit(&mut self, op: u32, v: &Value) -> Result<(), Rate> {
        let c = v.to_string().into_bytes();
        // tout d'un bloc : Discord n'aime pas recevoir l'en-tête à part
        let mut b = Vec::with_capacity(8 + c.len());
        b.extend(op.to_le_bytes()); b.extend((c.len() as u32).to_le_bytes()); b.extend(c);
        self.t.write_all(&b).await.map_err(|_| Rate::Coupe)?;
        self.t.flush().await.map_err(|_| Rate::Coupe)
    }
    /// Le message suivant. Peut être interrompu sans rien perdre : ce qui est arrivé reste dans `recu`.
    async fn lit(&mut self) -> Result<Value, Rate> {
        loop {
            if self.recu.len() >= 8 {
                let n = |i: usize| u32::from_le_bytes(self.recu[i..i + 4].try_into().unwrap());
                let (op, l) = (n(0), n(4) as usize);
                if l > 16 << 20 { return Err(Rate::Coupe) }
                if self.recu.len() >= 8 + l {
                    let c: Vec<u8> = self.recu.drain(..8 + l).skip(8).collect();
                    let v: Value = serde_json::from_slice(&c).unwrap_or(Value::Null);
                    match op { 1 => return Ok(v), 2 => return Err(Rate::Refus(v["code"].as_i64().unwrap_or(0), v["message"].as_str().unwrap_or("").into())), 3 => self.ecrit(4, &v).await?, _ => {} }
                    continue;
                }
            }
            let mut b = [0u8; 8192];
            let k = self.t.read(&mut b).await.map_err(|_| Rate::Coupe)?;
            if k == 0 { return Err(Rate::Coupe) }
            self.recu.extend_from_slice(&b[..k]);
        }
    }
    /// Pose une question et attend sa réponse ; ce qui arrive entre-temps est mis de côté.
    async fn demande(&mut self, cmd: &str, evt: Option<&str>, args: Value, max: u64) -> Result<Value, Rate> {
        self.n += 1;
        let cle = format!("gr-{}", self.n);
        let mut m = json!({ "cmd": cmd, "args": args, "nonce": cle });
        if let Some(e) = evt { m["evt"] = e.into() }
        self.ecrit(1, &m).await?;
        let fin = tokio::time::Instant::now() + Duration::from_secs(max);
        loop {
            let v = tokio::time::timeout_at(fin, self.lit()).await.map_err(|_| Rate::Refus(0, "Discord ne répond pas".into()))??;
            if v["nonce"].as_str() == Some(&cle) { return if v["evt"] == "ERROR" { Err(Rate::Refus(v["data"]["code"].as_i64().unwrap_or(0), v["data"]["message"].as_str().unwrap_or("").into())) } else { Ok(v["data"].clone()) } }
            self.attente.push_back(v);
        }
    }
    async fn suivant(&mut self) -> Result<Value, Rate> { match self.attente.pop_front() { Some(v) => Ok(v), None => self.lit().await } }
}

// ------------------------------------------------------------------------------------------------ autorisation
/// Ce que Discord donne quand tu acceptes : gardé chiffré, comme le jeton du bot.
#[derive(serde::Serialize, serde::Deserialize, Clone)]
struct Acces { acces: String, suite: String, fin: u64 }
fn maintenant() -> u64 { std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map_or(0, |d| d.as_secs()) }

async fn echange(appli: &str, secret: &str, plus: &[(&str, &str)]) -> Result<Acces, String> {
    let code = |s: &str| s.bytes().map(|b| if b.is_ascii_alphanumeric() || b"-._~".contains(&b) { (b as char).to_string() } else { format!("%{b:02X}") }).collect::<String>();
    let corps = [("client_id", appli), ("client_secret", secret)].iter().chain(plus).map(|(k, v)| format!("{k}={}", code(v))).collect::<Vec<_>>().join("&");
    let c = reqwest::Client::builder().timeout(Duration::from_secs(20)).build().map_err(|e| e.to_string())?;
    let r = c.post(format!("{}/oauth2/token", api())).header("Content-Type", "application/x-www-form-urlencoded").body(corps).send().await.map_err(|_| "Pas de connexion à Discord.".to_string())?;
    let bon = r.status().is_success();
    let v: Value = serde_json::from_str(&r.text().await.unwrap_or_default()).unwrap_or_default();
    match (bon, v["access_token"].as_str(), v["refresh_token"].as_str()) {
        (true, Some(a), Some(s)) => Ok(Acces { acces: a.into(), suite: s.into(), fin: maintenant() + v["expires_in"].as_u64().unwrap_or(3600) }),
        _ => Err(v["error_description"].as_str().or(v["error"].as_str()).unwrap_or("réponse inconnue").to_string()),
    }
}
fn garde(p: &Partage, a: Option<&Acces>) { p.config.lock().acces = a.and_then(|a| systeme::chiffre(&serde_json::to_string(a).ok()?)).unwrap_or_default(); p.sauve_bientot() }
fn garde_lu(p: &Partage) -> Option<Acces> { let c = p.config.lock().acces.clone(); serde_json::from_str(&systeme::dechiffre(&c)?).ok() }

fn explique(code: i64, m: &str) -> String {
    let b = m.to_lowercase();
    if b.contains("redirect") { "Il manque l'adresse de retour : sur la page de ton application, onglet OAuth2, ajoute http://127.0.0.1 dans « Redirects », puis enregistre.".into() }
    else if b.contains("invalid_client") || b.contains("client_secret") || b.contains("client secret") { "Discord refuse ce code secret. Sur la page de ton application, onglet OAuth2, clique sur « Reset Secret » et recopie-le.".into() }
    else if b.contains("scope") { "Discord refuse : il faut être connecté à Discord avec le compte qui a créé l'application (ou y être ajouté comme testeur).".into() }
    else if code == 5000 || b.contains("denied") || b.contains("cancel") { "Tu as refusé dans Discord. Clique sur « Connecter » pour recommencer.".into() }
    else { format!("Discord a répondu : {m}") }
}

/// Se fait reconnaître par Discord. `demander` : on a le droit d'ouvrir la fenêtre « Autoriser » (seulement si tu viens de cliquer).
async fn autorise(p: &Arc<Partage>, l: &mut Ligne, appli: &str, secret: &str, demander: bool) -> Result<bool, Rate> {
    if let Some(mut a) = garde_lu(p) {
        for essai in 0..2 {
            if a.fin < maintenant() + 3600 || essai > 0 {
                match echange(appli, secret, &[("grant_type", "refresh_token"), ("refresh_token", &a.suite)]).await { Ok(n) => { garde(p, Some(&n)); a = n } Err(e) if e.starts_with("Pas de connexion") => return Err(Rate::Coupe), Err(_) => break }
            }
            match l.demande("AUTHENTICATE", None, json!({ "access_token": a.acces }), 20).await { Ok(_) => return Ok(true), Err(Rate::Coupe) => return Err(Rate::Coupe), Err(_) => {} }
        }
        garde(p, None);
    }
    if !demander { p.local("reconnecter", "Clique sur « Connecter » pour autoriser à nouveau."); return Ok(false) }
    p.local("demande", "Regarde Discord : une fenêtre te demande d'autoriser. Clique sur « Autoriser ».");
    let r = l.demande("AUTHORIZE", None, json!({ "client_id": appli, "scopes": DROITS }), 300).await;
    let code = match r { Ok(v) => v["code"].as_str().unwrap_or("").to_string(), Err(Rate::Refus(c, m)) => { p.note(format!("autorisation : {c} {m}")); p.local("erreur", explique(c, &m)); return Ok(false) } Err(e) => return Err(e) };
    let mut faute = String::new();
    for retour in [None, Some(RETOURS[0]), Some(RETOURS[1])] {
        let mut q = vec![("grant_type", "authorization_code"), ("code", code.as_str())];
        if let Some(r) = retour { q.push(("redirect_uri", r)) }
        match echange(appli, secret, &q).await {
            Ok(a) => { garde(p, Some(&a)); return match l.demande("AUTHENTICATE", None, json!({ "access_token": a.acces }), 20).await { Ok(_) => Ok(true), Err(Rate::Refus(c, m)) => { p.local("erreur", explique(c, &m)); Ok(false) } Err(e) => Err(e) } }
            Err(e) => { let suite = e.to_lowercase().contains("redirect"); faute = e; if !suite { break } }
        }
    }
    p.note(format!("autorisation : {faute}"));
    p.local("erreur", explique(0, &faute));
    Ok(false)
}

// ------------------------------------------------------------------------------------------------ l'appel en cours
fn id(v: &Value) -> Option<u64> { v.as_str()?.parse().ok() }
fn membre(v: &Value) -> Option<(u64, Membre)> {
    let u = &v["user"];
    if u["bot"].as_bool() == Some(true) { return None }
    let s = &v["voice_state"]; let oui = |k: &str| s[k].as_bool().unwrap_or(false);
    let nom = [&v["nick"], &u["global_name"], &u["username"]].iter().find_map(|x| x.as_str().filter(|s| !s.is_empty())).unwrap_or("?").to_string();
    let sourd = oui("deaf") || oui("self_deaf");
    // `v.mute` : c'est toi qui l'as rendu muet chez toi ; on ne l'entend pas, son perso se tait aussi
    Some((id(&u["id"])?, Membre { nom, muet: oui("mute") || oui("self_mute") || oui("suppress") || sourd || v["mute"].as_bool().unwrap_or(false), sourd }))
}
const SUITES: [&str; 5] = ["VOICE_STATE_CREATE", "VOICE_STATE_UPDATE", "VOICE_STATE_DELETE", "SPEAKING_START", "SPEAKING_STOP"];

async fn entre(p: &Arc<Partage>, l: &mut Ligne, avant: &mut Option<String>) -> Result<(), Rate> {
    let v = l.demande("GET_SELECTED_VOICE_CHANNEL", None, json!({}), 15).await?;
    let neuf = v["id"].as_str().map(String::from);
    if *avant != neuf {
        if let Some(a) = avant.take() { for e in SUITES { match l.demande("UNSUBSCRIBE", Some(e), json!({ "channel_id": a }), 10).await { Err(Rate::Coupe) => return Err(Rate::Coupe), _ => {} } } }
        if let Some(n) = &neuf { for e in SUITES { l.demande("SUBSCRIBE", Some(e), json!({ "channel_id": n }), 10).await?; } }
        *avant = neuf.clone();
    }
    let appel = neuf.and_then(|n| n.parse().ok()).map(|salon| {
        let nom = match (v["type"].as_i64(), v["name"].as_str().unwrap_or("")) { (Some(1), _) => "Appel privé".to_string(), (Some(3), "") => "Appel de groupe".into(), (_, n) => n.to_string() };
        Appel { salon, nom, gens: v["voice_states"].as_array().into_iter().flatten().filter_map(membre).collect() }
    });
    p.note(match &appel { Some(a) => format!("appel en cours : « {} », {} personne(s)", a.nom, a.gens.len()), None => "plus dans aucun vocal".into() });
    p.appel_local(Some(appel));
    Ok(())
}

async fn session(p: &Arc<Partage>, l: &mut Ligne, pid: u32, appli: &str, demande: &mut tokio::sync::watch::Receiver<u32>) -> Result<(), Rate> {
    l.ecrit(0, &json!({ "v": 1, "client_id": appli })).await?;
    let v = tokio::time::timeout(Duration::from_secs(15), l.lit()).await.map_err(|_| Rate::Coupe)??;
    let moi = id(&v["data"]["user"]["id"]);
    if moi.is_some() { p.moi_est(0, moi) }
    let mut cliquer = false;
    loop {
        let secret = systeme::dechiffre(&p.config.lock().secret).unwrap_or_default();
        if !secret.is_empty() && autorise(p, l, appli, &secret, cliquer).await? { break }
        if secret.is_empty() { p.local("", "") }
        // rien à faire tant que tu n'as pas cliqué ; on lit quand même, pour savoir si Discord se ferme
        loop { tokio::select! { r = l.lit() => { r?; } _ = demande.changed() => { demande.borrow_and_update(); cliquer = true; break } } }
    }
    p.local("ok", "");
    p.note("branché sur le Discord de ce PC");
    l.demande("SUBSCRIBE", Some("VOICE_CHANNEL_SELECT"), json!({}), 15).await?;
    // le micro choisi dans Discord, pour écouter le même
    if let Ok(v) = l.demande("GET_VOICE_SETTINGS", None, json!({}), 10).await {
        let e = &v["input"]; let n = e["available_devices"].as_array().into_iter().flatten().find(|d| d["id"] == e["device_id"] && d["id"] != "default").and_then(|d| d["name"].as_str()).map(String::from);
        *p.micro_discord.lock() = n;
    }
    let mut salon = None;
    entre(p, l, &mut salon).await?;
    let mut son = Son::new(p.clone(), pid);
    loop {
        son.branche(p.source() == Source::Local && p.gens.lock().len() > 1);
        tokio::select! {
            v = l.suivant() => {
                let v = v?; let d = &v["data"];
                match v["evt"].as_str().unwrap_or("") {
                    "VOICE_CHANNEL_SELECT" => { if d["channel_id"].is_null() { p.appel_local(Some(None)) } son.tout_arrete(); entre(p, l, &mut salon).await? }
                    "VOICE_STATE_CREATE" | "VOICE_STATE_UPDATE" => if let Some((i, m)) = membre(d) { p.appel_change(|a| { a.gens.insert(i, m); }) },
                    "VOICE_STATE_DELETE" => if let Some(i) = id(&d["user"]["id"]) { son.parle(i, false); p.appel_change(|a| { a.gens.remove(&i); }) },
                    "SPEAKING_START" => if let Some(i) = id(&d["user_id"]) { son.parle(i, true) },
                    "SPEAKING_STOP" => if let Some(i) = id(&d["user_id"]) { son.parle(i, false) },
                    _ => {}
                }
            }
            _ = son.suite() => {}
            _ = demande.changed() => { demande.borrow_and_update(); if p.config.lock().secret.is_empty() { return Ok(()) } }
        }
    }
}

pub async fn tourne(p: Arc<Partage>) {
    let (mut jeton, mut demande) = (p.jeton.subscribe(), p.demande_local.subscribe());
    loop {
        let appli = application(&jeton.borrow_and_update());
        if let Some(a) = appli {
            if let Some((t, pid)) = ouvre().await {
                let mut l = Ligne { t, recu: vec![], attente: VecDeque::new(), n: 0 };
                let r = tokio::select! { r = session(&p, &mut l, pid, &a, &mut demande) => r, _ = jeton.changed() => Ok(()) };
                p.appel_local(None);
                if let Err(Rate::Refus(c, m)) = r { p.note(format!("Discord de ce PC : {c} {m}")); p.local("erreur", explique(c, &m)) }
                p.moi_est(0, None);
            }
            if p.local.lock().0 != "erreur" { let secret = !p.config.lock().secret.is_empty(); p.local(if secret { "ferme" } else { "" }, if secret { "Discord n'est pas ouvert sur ce PC." } else { "" }) }
        }
        tokio::select! { _ = tokio::time::sleep(Duration::from_secs(5)) => {} _ = jeton.changed() => jeton.mark_changed(), _ = demande.changed() => {} }
    }
}

// ------------------------------------------------------------------------------------------------ le son de l'appel
/// Discord dit qui parle, mais ne donne le son que mélangé : on prend ce que sort Discord sur ce PC et on le donne à celui qui parle.
struct Son { p: Arc<Partage>, pid: u32, oreille: crate::salon::Oreille, parlent: Vec<u64>, mixe: Mixe, source: Option<tokio::sync::mpsc::Receiver<Vec<i16>>>, essais: u32, prochain: tokio::time::Instant, muet: HashMap<u64, u32> }
impl Son {
    fn new(p: Arc<Partage>, pid: u32) -> Self { Self { p, pid, oreille: Default::default(), parlent: vec![], mixe: Default::default(), source: None, essais: 0, prochain: tokio::time::Instant::now(), muet: HashMap::new() } }
    fn branche(&mut self, oui: bool) {
        if !oui { self.source = None; return }
        if self.source.is_none() && self.essais < 3 && tokio::time::Instant::now() >= self.prochain {
            self.essais += 1; self.prochain = tokio::time::Instant::now() + Duration::from_secs(3);
            match systeme::son_de(self.pid) { Ok(r) => self.source = Some(r), Err(e) => { self.essais = 3; self.p.note(format!("son de Discord : {e}. Les bouches suivent seulement qui parle.")) } }
        }
    }
    fn parle(&mut self, i: u64, oui: bool) {
        let moi = self.p.moi() == Some(i);
        if moi { self.p.entendu(oui) }
        self.parlent.retain(|x| *x != i);
        if oui { self.parlent.push(i); self.muet.remove(&i); } else { self.muet.insert(i, 0); }
        if oui && self.source.is_none() && !(moi && self.p.micro_moi.load(Relaxed)) && self.p.source() == Source::Local { self.p.bavarde(i, self.p.t()) }
    }
    fn tout_arrete(&mut self) { for i in std::mem::take(&mut self.parlent) { self.muet.insert(i, 0); } }
    async fn suite(&mut self) {
        let son = match &mut self.source {
            Some(r) if !self.parlent.is_empty() || !self.muet.is_empty() => match tokio::time::timeout(Duration::from_millis(60), r.recv()).await { Ok(Some(s)) => Some(s), Ok(None) => { self.source = None; None } Err(_) => Some(vec![0; 320]) },
            // personne ne parle : on vide sans rien calculer
            Some(r) => { if r.recv().await.is_none() { self.source = None } return }
            None if self.parlent.is_empty() && self.muet.is_empty() => return std::future::pending().await,
            None => { tokio::time::sleep(Duration::from_millis(20)).await; None }
        };
        if self.p.source() != Source::Local { return }
        let moi = self.p.moi().filter(|_| self.p.micro_moi.load(Relaxed));
        match &son {
            Some(s) => for (i, m) in self.mixe.partage(s, &self.parlent, |i| self.p.crie(i)) { if Some(i) != moi { self.oreille.recoit(&self.p, i, Some(&m)) } },
            None => { let t = self.p.t(); for &i in &self.parlent { if Some(i) != moi { self.p.bavarde(i, t) } } }
        }
        // ceux qui viennent de se taire
        let (p, o) = (&self.p, &mut self.oreille);
        self.muet.retain(|i, n| { *n += 1; if Some(*i) != moi { if son.is_some() { o.recoit(p, *i, None) } else if *n > 4 { p.tais(*i) } } *n < 60 });
    }
}

/// Plusieurs personnes parlent en même temps : chacune reçoit le mélange, un peu décalé pour que les bouches ne bougent pas ensemble, et une seule peut crier.
#[derive(Default)]
pub struct Mixe { passe: VecDeque<i16> }
impl Mixe {
    pub fn partage(&mut self, s: &[i16], qui: &[u64], crie: impl Fn(u64) -> bool) -> Vec<(u64, Vec<i16>)> {
        self.passe.extend(s);
        while self.passe.len() > 16000 / 2 { self.passe.pop_front(); }
        // celui qui a le son en direct : celui qui crie déjà, sinon le dernier qui a pris la parole
        let chef = qui.iter().find(|i| crie(**i)).or(qui.last()).copied();
        qui.iter().enumerate().map(|(k, &i)| {
            if qui.len() == 1 { return (i, s.to_vec()) }
            let retard = if Some(i) == chef { 0 } else { 16 * (70 + 55 * (k % 4)) };
            let force = if Some(i) == chef { 0.7 } else { 0.4 };
            let fin = self.passe.len().saturating_sub(retard);
            let debut = fin.saturating_sub(s.len());
            (i, self.passe.range(debut..fin).map(|v| (*v as f32 * force) as i16).collect())
        }).collect()
    }
}

#[cfg(test)]
mod essais {
    use super::*;
    use tokio::net::UnixListener;
    #[test]
    fn numero_dans_le_jeton() {
        assert_eq!(application("MTIzNDU2Nzg5MDEyMzQ1Njc4.Gabcde.xyz").as_deref(), Some("123456789012345678"));
        assert_eq!(application("pas un jeton"), None);
        assert_eq!(application(""), None);
    }
    #[test]
    fn un_seul_crie_quand_ils_parlent_ensemble() {
        let mut m = Mixe::default(); let s: Vec<i16> = (0..320).map(|i| i * 50).collect();
        for _ in 0..30 { m.partage(&s, &[1], |_| false); }
        assert_eq!(m.partage(&s, &[1], |_| false), [(1, s.clone())]);
        let v = m.partage(&s, &[1, 2, 3], |i| i == 2);
        assert_eq!(v.iter().map(|x| (x.0, x.1.len())).collect::<Vec<_>>(), [(1, 320), (2, 320), (3, 320)]);
        let fort = |k: usize| v[k].1.iter().map(|x| *x as i64).max().unwrap();
        assert!(fort(1) > fort(0) && fort(1) > fort(2) && fort(1) < 320 * 50);
    }
    async fn recoit(s: &mut tokio::net::UnixStream) -> (u32, Value) {
        let mut h = [0; 8]; s.read_exact(&mut h).await.unwrap();
        let mut c = vec![0; u32::from_le_bytes(h[4..].try_into().unwrap()) as usize]; s.read_exact(&mut c).await.unwrap();
        (u32::from_le_bytes(h[..4].try_into().unwrap()), serde_json::from_slice(&c).unwrap())
    }
    async fn envoie(s: &mut tokio::net::UnixStream, v: Value) {
        let c = v.to_string().into_bytes(); let mut b = 1u32.to_le_bytes().to_vec(); b.extend((c.len() as u32).to_le_bytes()); b.extend(c);
        // en morceaux, comme ça peut arriver en vrai
        for k in b.chunks(37) { s.write_all(k).await.unwrap(); s.flush().await.unwrap(); tokio::task::yield_now().await }
    }
    fn vs(id: &str, nom: &str, muet: bool) -> Value { json!({ "nick": nom, "mute": false, "volume": 100, "voice_state": { "mute": false, "deaf": false, "self_mute": muet, "self_deaf": false, "suppress": false }, "user": { "id": id, "username": nom.to_lowercase(), "bot": false } }) }
    /// Un faux Discord : poignée de main, autorisation, appel privé, quelqu'un parle, puis on raccroche.
    #[test]
    fn appel_prive_de_bout_en_bout() {
        let d = std::env::temp_dir().join(format!("grv-local-{}", std::process::id()));
        std::fs::create_dir_all(&d).unwrap();
        std::env::set_var("XDG_RUNTIME_DIR", &d); std::env::set_var("GRANDRAID_DOSSIER", d.join("donnees"));
        tokio::runtime::Builder::new_multi_thread().worker_threads(2).enable_all().build().unwrap().block_on(async {
            let web = tokio::net::TcpListener::bind("127.0.0.1:0").await.unwrap();
            std::env::set_var("GRANDRAID_API", format!("http://{}", web.local_addr().unwrap())); std::env::set_var("NO_PROXY", "127.0.0.1");
            let vus = Arc::new(parking_lot::Mutex::new(vec![])); let w = vus.clone();
            tokio::spawn(async move { loop { let (mut s, _) = web.accept().await.unwrap(); let mut b = vec![0; 4096]; let mut t = String::new();
                while !t.contains("grant_type") { let n = s.read(&mut b).await.unwrap(); if n == 0 { break } t += &String::from_utf8_lossy(&b[..n]) }
                let refus = !t.contains("redirect_uri"); w.lock().push(t.rsplit("\r\n\r\n").next().unwrap().to_string());
                let (code, c) = if refus { (400, r#"{"error":"invalid_request","error_description":"Missing \"redirect_uri\" in request."}"#) } else { (200, r#"{"access_token":"AAA","refresh_token":"RRR","expires_in":604800}"#) };
                s.write_all(format!("HTTP/1.1 {code} X\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{c}", c.len()).as_bytes()).await.unwrap(); } });
            let e = UnixListener::bind(d.join("discord-ipc-0")).unwrap();
            let p = Arc::new(Partage::new(Default::default(), "MTIzNDU2Nzg5MDEyMzQ1Njc4.Gabcde.xyz".into()));
            p.config.lock().micro_moi = false;
            let q = p.clone(); tokio::spawn(async move { tourne(q).await });
            let (mut s, _) = e.accept().await.unwrap();
            let (op, v) = recoit(&mut s).await; assert_eq!((op, v["client_id"].as_str()), (0, Some("123456789012345678")));
            envoie(&mut s, json!({ "cmd": "DISPATCH", "evt": "READY", "data": { "v": 1, "user": { "id": "900", "username": "evan" } } })).await;
            let attend = |f: Box<dyn Fn(&Partage) -> bool + Send>| { let p = p.clone(); async move { for _ in 0..300 { if f(&p) { return true } tokio::time::sleep(Duration::from_millis(10)).await } false } };
            assert!(attend(Box::new(|p| p.moi() == Some(900))).await, "sait qui je suis sans autorisation");
            // je colle le code secret et je clique
            p.config.lock().secret = systeme::chiffre("SECRET").unwrap(); p.demande_local.send_modify(|n| *n += 1);
            let (_, v) = recoit(&mut s).await; assert_eq!(v["cmd"], "AUTHORIZE"); assert_eq!(v["args"]["scopes"], json!(["identify", "rpc", "rpc.voice.read"]));
            assert!(attend(Box::new(|p| p.local.lock().0 == "demande")).await);
            envoie(&mut s, json!({ "cmd": "AUTHORIZE", "data": { "code": "CCC" }, "nonce": v["nonce"] })).await;
            let mut abonnes = vec![];
            loop {
                let (_, v) = recoit(&mut s).await;
                let data = match v["cmd"].as_str().unwrap() {
                    "AUTHENTICATE" => { assert_eq!(v["args"]["access_token"], "AAA"); json!({}) }
                    "GET_VOICE_SETTINGS" => json!({ "input": { "device_id": "x", "available_devices": [{ "id": "default", "name": "Default" }, { "id": "x", "name": "Micro bleu" }] } }),
                    "GET_SELECTED_VOICE_CHANNEL" => { envoie(&mut s, json!({ "cmd": "DISPATCH", "evt": "VOICE_STATE_CREATE", "data": vs("902", "Ink", false) })).await; json!({ "id": "77", "type": 1, "guild_id": null, "name": "", "voice_states": [vs("900", "Evan", false), vs("901", "Luna", true)] }) }
                    "SUBSCRIBE" => { abonnes.push(v["evt"].as_str().unwrap().to_string()); json!({ "evt": v["evt"] }) }
                    c => panic!("{c}"),
                };
                let fini = abonnes.len() == 6;
                envoie(&mut s, json!({ "cmd": v["cmd"], "data": data, "nonce": v["nonce"] })).await;
                if fini { break }
            }
            assert!(attend(Box::new(|p| p.gens.lock().keys().copied().collect::<Vec<_>>() == [900, 901, 902])).await, "{:?}", p.gens.lock());
            assert!(p.gens.lock()[&901].muet && p.local.lock().0 == "ok" && p.micro_discord.lock().as_deref() == Some("Micro bleu"));
            assert_eq!(vus.lock().len(), 2, "réessaie avec l'adresse de retour");
            assert!(vus.lock()[1].contains("code=CCC") && vus.lock()[1].contains("redirect_uri=http%3A%2F%2F127.0.0.1"));
            // Ink parle : sa bouche bouge, et elle seule
            envoie(&mut s, json!({ "cmd": "DISPATCH", "evt": "SPEAKING_START", "data": { "user_id": "902", "channel_id": "77" } })).await;
            assert!(attend(Box::new(|p| p.gens.lock()[&902].etat == voix::Etat::Parle)).await);
            assert_eq!(p.gens.lock()[&900].etat, voix::Etat::Silence);
            envoie(&mut s, json!({ "cmd": "DISPATCH", "evt": "SPEAKING_STOP", "data": { "user_id": "902", "channel_id": "77" } })).await;
            assert!(attend(Box::new(|p| p.gens.lock()[&902].etat == voix::Etat::Silence)).await);
            envoie(&mut s, json!({ "cmd": "DISPATCH", "evt": "VOICE_STATE_DELETE", "data": vs("901", "Luna", true) })).await;
            assert!(attend(Box::new(|p| p.gens.lock().len() == 2)).await);
            // je raccroche : plus personne, même si les autres continuent
            envoie(&mut s, json!({ "cmd": "DISPATCH", "evt": "VOICE_CHANNEL_SELECT", "data": { "channel_id": null, "guild_id": null } })).await;
            assert!(attend(Box::new(|p| p.gens.lock().is_empty())).await);
            // Discord se ferme
            drop(s);
            assert!(attend(Box::new(|p| p.local.lock().0 == "ferme")).await);
        });
        let _ = std::fs::remove_dir_all(d);
    }
}
