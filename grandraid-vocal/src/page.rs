//! Page des réglages, servie seulement sur ce PC (127.0.0.1) avec une clé au hasard : elle ne coûte rien quand elle est fermée.

use crate::{config::{self, Config}, habit::{self, Tenue}, perso, salon::{Partage, MICRO}, systeme};
use serde_json::{json, Value};
use std::{collections::HashMap, hash::{BuildHasher, Hasher}, io::{BufRead, BufReader, Read, Write}, net::{TcpListener, TcpStream}, sync::{atomic::Ordering::Relaxed, Arc}, time::Duration};
use voix::Etat;

fn cle_au_hasard() -> String { (0..4).map(|i| { let mut h = std::collections::hash_map::RandomState::new().build_hasher(); h.write_u64(i ^ std::process::id() as u64); format!("{:016x}", h.finish()) }).collect() }

pub fn demarre(p: Arc<Partage>) -> std::io::Result<String> {
    let e = TcpListener::bind(("127.0.0.1", 0))?;
    let port = e.local_addr()?.port();
    let cle = cle_au_hasard();
    let adresse = format!("http://127.0.0.1:{port}/?c={cle}");
    std::thread::Builder::new().name("page".into()).spawn(move || {
        for s in e.incoming().flatten() { let (p, cle) = (p.clone(), cle.clone()); let _ = std::thread::Builder::new().stack_size(512 << 10).spawn(move || { let _ = repond(s, &p, port, &cle); }); }
    })?;
    Ok(adresse)
}

struct Reponse(u16, &'static str, Vec<u8>, bool);
fn j(v: Value) -> Reponse { Reponse(200, "application/json", v.to_string().into_bytes(), false) }
fn erreur(m: &str) -> Reponse { Reponse(400, "application/json", json!({ "erreur": m }).to_string().into_bytes(), false) }

fn repond(mut s: TcpStream, p: &Arc<Partage>, port: u16, cle: &str) -> std::io::Result<()> {
    s.set_read_timeout(Some(Duration::from_secs(20)))?;
    s.set_nodelay(true)?;
    let mut l = BufReader::new(s.try_clone()?);
    loop {
        let mut ligne = String::new();
        if l.by_ref().take(8192).read_line(&mut ligne)? == 0 { return Ok(()) }
        let mut m = ligne.split_whitespace();
        let (methode, cible) = (m.next().unwrap_or("").to_string(), m.next().unwrap_or("/").to_string());
        let (mut taille, mut hote, mut origine, mut cle_recue) = (0usize, String::new(), None, String::new());
        loop {
            let mut h = String::new();
            if l.by_ref().take(8192).read_line(&mut h)? == 0 || h.trim().is_empty() { break }
            let Some((n, v)) = h.split_once(':') else { continue };
            match n.to_ascii_lowercase().as_str() { "content-length" => taille = v.trim().parse().unwrap_or(0), "host" => hote = v.trim().into(), "origin" => origine = Some(v.trim().to_string()), "x-cle" => cle_recue = v.trim().into(), _ => {} }
        }
        if taille > 1 << 20 { return Ok(()) }
        let mut corps = vec![0; taille];
        l.read_exact(&mut corps)?;
        let (chemin, q) = cible.split_once('?').unwrap_or((&cible, ""));
        let q: HashMap<&str, String> = q.split('&').filter_map(|x| x.split_once('=')).map(|(a, b)| (a, decode(b))).collect();
        let ici = format!("127.0.0.1:{port}");
        // seule notre page, avec la bonne clé, a le droit de parler à l'appli (un site web ouvert à côté ne peut pas)
        let permis = hote == ici && origine.is_none_or(|o| o == format!("http://{ici}")) && (cle_recue == cle || q.get("c").is_some_and(|c| c == cle));
        let r = if !permis { Reponse(403, "text/plain; charset=utf-8", "Ouvre les réglages depuis l'icône de Grand Raid Vocal.".into(), false) } else { traite(p, &methode, chemin, &q, &corps) };
        let titre = match r.0 { 200 => "OK", 403 => "Forbidden", 404 => "Not Found", _ => "Bad Request" };
        write!(s, "HTTP/1.1 {} {titre}\r\nContent-Type: {}\r\nContent-Length: {}\r\nCache-Control: {}\r\nX-Content-Type-Options: nosniff\r\nReferrer-Policy: no-referrer\r\nX-Frame-Options: DENY\r\n\r\n", r.0, r.1, r.2.len(), if r.3 { "private, max-age=3600" } else { "no-store" })?;
        s.write_all(&r.2)?;
        s.flush()?;
    }
}

fn decode(s: &str) -> String {
    let (b, mut v, mut i) = (s.as_bytes(), vec![], 0);
    while i < b.len() { match b[i] { b'%' if i + 2 < b.len() => { v.push(u8::from_str_radix(std::str::from_utf8(&b[i + 1..i + 3]).unwrap_or("20"), 16).unwrap_or(32)); i += 2 } b'+' => v.push(b' '), c => v.push(c) } i += 1 }
    String::from_utf8_lossy(&v).into_owned()
}

fn fusionne(a: &mut Value, b: &Value) {
    match (a, b) { (Value::Object(a), Value::Object(b)) => for (k, v) in b { fusionne(a.entry(k.clone()).or_insert(json!({})), v) }, (a, b) => *a = b.clone() }
}

/// Applique un changement de réglage partiel envoyé par la page.
pub fn applique(p: &Partage, m: &Value) -> Result<(), String> {
    if ["jeton", "secret", "acces"].iter().any(|k| m.get(k).is_some()) { return Err("réglage inconnu".into()) }
    let (avant, apres) = {
        let mut c = p.config.lock();
        let mut v = serde_json::to_value(&*c).map_err(|e| e.to_string())?;
        fusionne(&mut v, m);
        let mut n: Config = serde_json::from_value(v).map_err(|e| format!("réglage refusé : {e}"))?;
        n.borne();
        let avant = std::mem::replace(&mut *c, n);
        (avant, c.clone())
    };
    if avant.demarrage != apres.demarrage { systeme::demarrage(apres.demarrage) }
    p.sauve_bientot();
    p.change();
    Ok(())
}

/// Tout ce qu'on peut choisir pour l'allure d'un perso.
fn tenues() -> Value {
    let zones: serde_json::Map<String, Value> = perso::paquets().iter().map(|p| (p.cle().to_string(), json!(crate::skin::liste_zones(p.cle())))).collect();
    json!({ "cadres": habit::cadres().iter().map(|c| (c.cle, c.nom())).collect::<Vec<_>>(), "effets": habit::EFFETS, "objets": habit::OBJETS, "coiffes": habit::COIFFES, "matieres": crate::skin::MATIERES.iter().map(|m| (m.0, m.1)).collect::<Vec<_>>(), "zones": zones })
}

fn traite(p: &Arc<Partage>, methode: &str, chemin: &str, q: &HashMap<&str, String>, corps: &[u8]) -> Reponse {
    match (methode, chemin) {
        ("GET", "/") => Reponse(200, "text/html; charset=utf-8", include_bytes!("page.html").to_vec(), false),
        ("GET", "/etat") => {
            let t = p.t();
            let c = p.config.lock().clone();
            let gens: Vec<Value> = p.gens.lock().iter().map(|(i, g)| {
                let etat = g.essai.filter(|e| e.1 > t).map_or(g.etat, |e| e.0);
                let r = c.reglages_voix(*i);
                let mot = ["silence", "parle", "crie", "silence"][etat as usize];
                json!({ "id": i.to_string(), "nom": g.nom, "muet": g.muet, "sourd": g.sourd, "etat": mot, "bouche": g.ouverture, "db": g.db, "habitude": g.habitude, "cri": g.habitude + r.cri_db, "voix": g.voix, "paquets": g.paquets, "demo": *i < MICRO, "micro": *i == MICRO })
            }).collect();
            j(json!({ "appli": crate::local::application(&p.jeton.borrow()), "statut": &*p.statut.lock(), "local": { "etape": p.local.lock().0, "message": p.local.lock().1 }, "moi": p.moi().map(|m| m.to_string()), "source": match p.source() { crate::salon::Source::Rien => "", crate::salon::Source::Bot => "bot", crate::salon::Source::Local => "local" }, "gens": gens, "clips": p.clips.lock().iter().enumerate().rev().take(12).map(|(i, c)| json!({ "n": i, "clip": c })).collect::<Vec<_>>(), "edition": p.edition.load(Relaxed), "caches": p.caches.load(Relaxed), "micro": p.micro.load(Relaxed), "rev": p.rev.load(Relaxed), "calcul": systeme::usage().0, "memoire": systeme::usage().1, "coeurs": std::thread::available_parallelism().map_or(1, |n| n.get()), "t": t }))
        }
        ("GET", "/config") => {
            let mut v = serde_json::to_value(&*p.config.lock()).unwrap_or_default();
            let plein = |k: &str| v[k].as_str().is_some_and(|s| !s.is_empty());
            let (a, b) = (plein("jeton"), plein("secret"));
            if let Some(o) = v.as_object_mut() { for k in ["jeton", "secret", "acces"] { o.remove(k); } }
            let persos: Vec<Value> = perso::tous(&config::dossier().join("persos")).iter().map(|(c, n, k)| json!({ "cle": c, "nom": n, "couleur": k })).collect();
            j(json!({ "config": v, "a_jeton": a, "a_secret": b, "micros": systeme::micros(), "disque": crate::film::Atelier::place(&config::dossier().join("cache")) >> 20, "persos": persos, "tenues": tenues(), "ffmpeg": crate::clips::ffmpeg().is_some(), "dossiers": crate::clips::dossiers(&p.config.lock().clips).iter().map(|d| d.display().to_string()).collect::<Vec<_>>(), "version": env!("CARGO_PKG_VERSION") }))
        }
        ("GET", "/journal") => Reponse(200, "text/plain; charset=utf-8", {
            let [n, a, b] = [0, 1, 2].map(|i| p.chrono[i].load(Relaxed));
            let (c, m) = systeme::usage();
            format!("{}\n\n{n} images montrées : {:.2} ms chacune, plus {:.2} ms pour Windows. Depuis le début : {c:.1} s de calcul en {:.0} s, {} Mo de mémoire.", p.journal(), a as f64 / 1e6 / n.max(1) as f64, b as f64 / 1e6 / n.max(1) as f64, p.t(), m >> 20).into_bytes()
        }, false),
        ("GET", "/apercu") => {
            // un perso au repos avec une tenue (celle envoyée) : ce qu'on voit est ce qu'on aura
            let v = |k: &str| q.get(k).map_or("", |s| s.as_str());
            let perso = v("p");
            if perso.contains(['/', '\\']) || perso.contains("..") { return erreur("nom refusé") }
            let Ok(t) = serde_json::from_str::<Tenue>(v("t")) else { return erreur("tenue illisible") };
            let cadrage = t.cadrage(serde_json::from_value(json!(v("k"))).ok(), p.config.lock().cadrage);
            let cle = perso::Cle { perso: perso.into(), hauteur: v("h").parse::<u32>().unwrap_or(150).clamp(40, 480), cadrage, contour: false, cadre: false, skin: Default::default() };
            match crate::habit::apercu(&cle, &t, match v("e") { "crie" => Etat::Crie, "parle" => Etat::Parle, _ => Etat::Silence }) { Some(o) => Reponse(200, "image/png", o, !perso.starts_with("perso:")), None => erreur("aperçu impossible") }
        }
        ("GET", "/vignette") => {
            let vide = String::new();
            let (k, v) = (q.get("p").unwrap_or(&vide), q.get("v").map_or("", |s| s.as_str()));
            if k.contains(['/', '\\']) || k.contains("..") { return erreur("nom refusé") }
            match perso::vignette(k, v, &config::dossier().join("persos")) { Some(o) => Reponse(200, "image/png", o, !k.starts_with("perso:")), None => erreur("perso inconnu") }
        }
        ("POST", "/config") => match serde_json::from_slice(corps).map_err(|e| e.to_string()).and_then(|m| applique(p, &m)) { Ok(()) => j(json!({ "ok": true })), Err(e) => erreur(&e) },
        ("POST", "/jeton") => {
            let v: Value = serde_json::from_slice(corps).unwrap_or_default();
            let t = v["jeton"].as_str().unwrap_or("").trim().trim_start_matches("Bot ").to_string();
            if !t.is_empty() && (t.split('.').count() != 3 || t.len() < 50 || t.len() > 120) { return erreur("Ça ne ressemble pas à un jeton de bot. Il est long, avec deux points dedans : « Reset Token » puis « Copy » sur la page du bot.") }
            let Some(x) = (if t.is_empty() { Some(String::new()) } else { systeme::chiffre(&t) }) else { return erreur("Windows n'a pas réussi à protéger le jeton.") };
            p.config.lock().jeton = x;
            p.sauve_bientot();
            p.jeton.send_replace(t);
            j(json!({ "ok": true }))
        }
        ("POST", "/local") => {
            // code secret de l'application : pour se brancher sur le Discord de ce PC (MP et groupes)
            let v: Value = serde_json::from_slice(corps).unwrap_or_default();
            if let Some(s) = v["secret"].as_str().map(str::trim) {
                if !s.is_empty() && (!(24..=64).contains(&s.len()) || s.contains('.') || !s.is_ascii()) { return erreur("Ça ne ressemble pas au code secret. Il se trouve dans l'onglet OAuth2, bouton « Reset Secret » (ce n'est pas le jeton du bot).") }
                let Some(x) = (if s.is_empty() { Some(String::new()) } else { systeme::chiffre(s) }) else { return erreur("Windows n'a pas réussi à protéger ce code.") };
                let mut c = p.config.lock();
                (c.secret, c.acces) = (x, String::new());
            } else if p.config.lock().secret.is_empty() { return erreur("Colle d'abord le code secret.") }
            p.sauve_bientot();
            p.local.lock().0 = "";
            p.demande_local.send_modify(|n| *n += 1);
            j(json!({ "ok": true }))
        }
        ("POST", "/action") => {
            let v: Value = serde_json::from_slice(corps).unwrap_or_default();
            let oui = v["oui"].as_bool().unwrap_or(false);
            match v["nom"].as_str().unwrap_or("") {
                "edition" => { p.edition.store(oui, Relaxed); if oui { p.caches.store(false, Relaxed) } p.change() }
                "cacher" => { p.caches.store(oui, Relaxed); p.change() }
                "demo" => p.demo(oui),
                "micro" => if let Err(e) = systeme::micro(p, oui) { return erreur(&e) },
                "essai" => {
                    let e = match v["etat"].as_str() { Some("crie") => Etat::Crie, _ => Etat::Parle };
                    let t = p.t();
                    if let Some(g) = v["id"].as_str().and_then(|i| i.parse().ok()).and_then(|i: u64| p.gens.lock().get_mut(&i).map(|g| g.essai = Some((e, t + 2.2)))) { let _ = g; p.reveille() }
                }
                "replacer" => { for g in p.config.lock().gens.values_mut() { g.place = None } p.sauve_bientot(); p.change() }
                "clip" => if let Some(d) = v["n"].as_u64().and_then(|i| p.clips.lock().get(i as usize).and_then(|c| c.fichier.parent().map(|d| d.to_path_buf()))) { systeme::ouvre_dossier(&d) },
                "dossier" => systeme::ouvre_dossier(&config::dossier().join("persos")),
                "quitter" => { p.fin.store(true, Relaxed); p.reveille() }
                _ => return erreur("action inconnue"),
            }
            j(json!({ "ok": true }))
        }
        _ => Reponse(404, "text/plain; charset=utf-8", "Rien ici.".into(), false),
    }
}
