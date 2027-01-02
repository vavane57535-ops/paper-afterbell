//! Le bot : entre tout seul dans le vocal où tu es, et reçoit la voix de chacun séparément.
//! Il n'enregistre rien et ne parle pas.

use crate::salon::{Appel, Membre, Oreille, Partage, Source, Statut};
use parking_lot::Mutex;
use serenity::{all::{ChannelId, Client, Context, EventHandler, GatewayIntents, Guild, GuildId, Ready, UnavailableGuild, VoiceState}, async_trait};
use songbird::{driver::{Channels, DecodeConfig, DecodeMode, SampleRate}, events::{CoreEvent, Event, EventContext, EventHandler as VoixHandler}, Config as SConfig, SerenityInit, Songbird};
use std::{collections::HashMap, num::NonZeroU8, sync::Arc, time::Duration};

#[derive(Clone)]
struct Qui { salon: ChannelId, nom: String, muet: bool, sourd: bool }

/// Tout ce qu'on sait des vocaux des serveurs où est le bot.
#[derive(Default)]
struct Carte { gens: HashMap<(GuildId, u64), Qui>, serveurs: HashMap<GuildId, String>, salons: HashMap<ChannelId, String>, ici: Option<(GuildId, ChannelId)>, bot: u64 }

struct Bot { p: Arc<Partage>, carte: Arc<Mutex<Carte>>, voix: Arc<Songbird>, tour: Arc<tokio::sync::Mutex<()>> }

impl Bot {
    /// Met le bot là où est « moi », et la liste des persos à jour.
    async fn suis(&self) {
        self.liste(); // tout de suite : si tu viens de partir, les persos disparaissent sans attendre le bot
        let _tour = self.tour.lock().await; // un seul déplacement à la fois
        let moi = self.p.moi();
        let (voulu, ici) = {
            let c = self.carte.lock();
            let v = match moi { Some(m) => c.gens.iter().find(|(k, _)| k.1 == m).map(|(k, q)| (k.0, q.salon)), None => c.ici.filter(|(g, s)| c.gens.iter().any(|(k, q)| k.0 == *g && q.salon == *s)).or_else(|| c.gens.iter().next().map(|(k, q)| (k.0, q.salon))) };
            (v, c.ici)
        };
        if voulu != ici {
            if let Some((g, _)) = ici { if voulu.map(|v| v.0) != Some(g) { let _ = self.voix.remove(g).await; self.p.note("bot sorti du vocal") } }
            self.carte.lock().ici = None;
            if let Some((g, s)) = voulu {
                if ici.is_none() && self.voix.get(g).is_some() { let _ = self.voix.remove(g).await; } // reste d'une connexion coupée
                let appel = self.voix.get_or_insert(g);
                {
                    let mut a = appel.lock().await;
                    a.remove_all_global_events();
                    let r = Recepteur(Arc::new(Ecoute { p: self.p.clone(), qui: Default::default(), oreille: Default::default(), carte: self.carte.clone() }));
                    for e in [CoreEvent::SpeakingStateUpdate, CoreEvent::VoiceTick, CoreEvent::ClientDisconnect, CoreEvent::DriverConnect, CoreEvent::DriverReconnect, CoreEvent::DriverDisconnect] { a.add_global_event(e.into(), r.clone()) }
                }
                let nom = self.carte.lock().salons.get(&s).cloned().unwrap_or_else(|| "vocal".into());
                match self.voix.join(g, s).await {
                    Ok(_) => { self.carte.lock().ici = Some((g, s)); self.p.note(format!("bot entré dans « {nom} »")); let mut st = self.p.statut.lock(); st.etape = "vocal"; st.salon = nom; st.message.clear() }
                    Err(e) => { let _ = self.voix.remove(g).await; self.p.note(format!("impossible d'entrer dans « {nom} » : {e}")); let mut st = self.p.statut.lock(); st.etape = "bloque"; st.message = format!("Le bot n'arrive pas à entrer dans « {nom} ». Vérifie qu'il a le droit de voir ce salon et de s'y connecter, et que le salon n'est pas plein."); st.salon.clear() }
                }
            } else { let mut st = self.p.statut.lock(); st.etape = "attente"; st.salon.clear(); st.message.clear() }
        }
        self.liste();
    }

    /// Les gens du vocal où est le bot (sans les bots).
    fn liste(&self) {
        let c = self.carte.lock();
        let appel = c.ici.map(|(g, s)| Appel { salon: s.get(), nom: c.salons.get(&s).cloned().unwrap_or_default(), gens: c.gens.iter().filter(|(k, q)| k.0 == g && q.salon == s).map(|(k, q)| (k.1, Membre { nom: q.nom.clone(), muet: q.muet || q.sourd, sourd: q.sourd })).collect() });
        drop(c);
        self.p.appel_bot(appel);
    }
    fn serveurs(&self) { let mut v: Vec<String> = self.carte.lock().serveurs.values().cloned().collect(); v.sort(); self.p.statut.lock().serveurs = v }
}

#[async_trait]
impl EventHandler for Bot {
    async fn ready(&self, ctx: Context, r: Ready) {
        // le propriétaire du bot, c'est toi : les persos te suivent sans que tu aies à le dire
        if let Ok(a) = ctx.http.get_current_application_info().await { self.p.moi_est(1, a.team.map(|t| t.owner_user_id.get()).or(a.owner.map(|o| o.id.get()))) }
        self.carte.lock().bot = r.user.id.get();
        self.p.note(format!("bot connecté ({} serveur(s))", r.guilds.len()));
        {
            let mut s = self.p.statut.lock();
            s.etape = if r.guilds.is_empty() { "inviter" } else { "attente" };
            s.message.clear();
            s.bot = r.user.name.clone();
            s.invitation = format!("https://discord.com/oauth2/authorize?client_id={}&scope=bot&permissions=1049600", r.application.id);
        }
    }
    async fn guild_create(&self, _: Context, g: Guild, _: Option<bool>) {
        {
            let mut c = self.carte.lock();
            c.serveurs.insert(g.id, g.name.clone());
            for (i, s) in &g.channels { c.salons.insert(*i, s.name.clone()); }
            c.gens.retain(|k, _| k.0 != g.id);
            for (u, v) in &g.voice_states {
                let (Some(salon), m) = (v.channel_id, g.members.get(u).or(v.member.as_ref())) else { continue };
                if m.is_some_and(|m| m.user.bot) || u.get() == c.bot { continue }
                let nom = m.map_or_else(|| format!("Membre {}", u.get() % 10000), |m| m.display_name().to_string());
                c.gens.insert((g.id, u.get()), Qui { salon, nom, muet: v.self_mute || v.mute, sourd: v.self_deaf || v.deaf });
            }
        }
        { let mut s = self.p.statut.lock(); if s.etape == "inviter" { s.etape = "attente" } }
        self.serveurs();
        self.suis().await;
    }
    async fn guild_delete(&self, _: Context, g: UnavailableGuild, _: Option<Guild>) {
        if g.unavailable { return }
        { let mut c = self.carte.lock(); c.serveurs.remove(&g.id); c.gens.retain(|k, _| k.0 != g.id) }
        self.serveurs();
        self.suis().await;
    }
    async fn voice_state_update(&self, _: Context, _: Option<VoiceState>, n: VoiceState) {
        let Some(g) = n.guild_id else { return };
        let u = n.user_id.get();
        {
            let mut c = self.carte.lock();
            if u == c.bot {
                // déplacé à la main : on note où il est, « suis » le ramènera près de toi
                if let (Some(s), Some(i)) = (n.channel_id, c.ici) { if i.0 == g { c.ici = Some((g, s)) } }
            } else if n.member.as_ref().is_some_and(|m| m.user.bot) { return }
            else {
                match n.channel_id {
                    Some(salon) => { let avant = c.gens.get(&(g, u)).map(|q| q.nom.clone()); let nom = n.member.as_ref().map(|m| m.display_name().to_string()).or(avant).unwrap_or_else(|| format!("Membre {}", u % 10000)); c.gens.insert((g, u), Qui { salon, nom, muet: n.self_mute || n.mute, sourd: n.self_deaf || n.deaf }); }
                    None => { c.gens.remove(&(g, u)); }
                }
            }
        }
        let bot = self.carte.lock().bot;
        if u == bot && n.channel_id.is_none() {
            // vraiment sorti (et pas seulement en train de changer de salon) ?
            tokio::time::sleep(Duration::from_secs(3)).await;
            let _tour = self.tour.lock().await;
            let dehors = match self.voix.get(g) { Some(a) => a.lock().await.current_channel().is_none(), None => true };
            if dehors { let mut c = self.carte.lock(); if c.ici.is_some_and(|i| i.0 == g) { c.ici = None } }
        }
        self.suis().await;
    }
}

struct Ecoute { p: Arc<Partage>, qui: Mutex<HashMap<u32, u64>>, oreille: Mutex<Oreille>, carte: Arc<Mutex<Carte>> }
#[derive(Clone)]
struct Recepteur(Arc<Ecoute>);

#[async_trait]
impl VoixHandler for Recepteur {
    async fn act(&self, ctx: &EventContext<'_>) -> Option<Event> {
        let e = &self.0;
        match ctx {
            EventContext::SpeakingStateUpdate(s) => if let Some(u) = s.user_id { if e.qui.lock().insert(s.ssrc, u.0) != Some(u.0) { e.p.note("nouvelle voix reconnue") } },
            EventContext::VoiceTick(t) => {
                if e.p.source() != Source::Bot { return None }
                let (qui, mut o) = (e.qui.lock(), e.oreille.lock());
                for (s, d) in &t.speaking { if let Some(&u) = qui.get(s) { o.recoit(&e.p, u, d.decoded_voice.as_deref().filter(|v| !v.is_empty())) } }
                for s in &t.silent { if let Some(&u) = qui.get(s) { o.recoit(&e.p, u, None) } }
            }
            EventContext::ClientDisconnect(d) => { e.qui.lock().retain(|_, u| *u != d.user_id.0); e.oreille.lock().oublie(d.user_id.0) }
            EventContext::DriverConnect(_) => e.p.note("son du vocal connecté"),
            EventContext::DriverReconnect(_) => e.p.note("son du vocal reconnecté"),
            EventContext::DriverDisconnect(d) => if let Some(r) = &d.reason { e.p.note(format!("son du vocal coupé : {r:?}")); e.carte.lock().ici = None },
            _ => {}
        }
        None
    }
}

fn explique(e: &serenity::Error) -> String {
    let t = format!("{e:?}");
    if t.contains("InvalidAuthentication") || t.contains("InvalidToken") || t.contains("401") { "Discord refuse ce jeton. Recopie-le : sur la page du bot, clique sur « Reset Token » puis « Copy ».".into() } else if t.contains("DisallowedGatewayIntents") { "Discord refuse les permissions demandées par le bot.".into() } else { "Pas de connexion à Discord. Je réessaie tout seul.".into() }
}

async fn session(p: Arc<Partage>, jeton: &str) -> Result<(), serenity::Error> {
    let carte = Arc::new(Mutex::new(Carte::default()));
    let mode = DecodeMode::Decode(DecodeConfig::new(Channels::Mono, SampleRate::Hz16000));
    let voix = Songbird::serenity_from_config(SConfig::default().decode_mode(mode).playout_buffer_length(NonZeroU8::new(1).unwrap()));
    let bot = Arc::new(Bot { p: p.clone(), carte: carte.clone(), voix: voix.clone(), tour: Default::default() });
    let mut reglages = serenity::cache::Settings::default();
    reglages.max_messages = 0;
    let mut client = Client::builder(jeton, GatewayIntents::GUILDS | GatewayIntents::GUILD_VOICE_STATES).event_handler_arc(bot.clone()).cache_settings(reglages).register_songbird_with(voix.clone()).await?;
    let (eclats, suivi) = (client.shard_manager.clone(), {
        // « c'est moi » changé, ou son coupé : on se replace
        let (b, p) = (bot.clone(), p.clone());
        tokio::spawn(async move { let mut avant = p.moi(); loop { tokio::time::sleep(Duration::from_secs(2)).await; let m = p.moi(); let perdu = { let c = b.carte.lock(); c.ici.is_none() && !c.gens.is_empty() && m.is_none_or(|m| c.gens.keys().any(|k| k.1 == m)) }; if m != avant || perdu { avant = m; if perdu { tokio::time::sleep(Duration::from_secs(4)).await } b.suis().await } } })
    });
    let mut change = p.jeton.subscribe();
    change.mark_unchanged();
    let r = tokio::select! { r = client.start() => r, _ = change.changed() => Ok(()) };
    suivi.abort();
    let ici = carte.lock().ici;
    if let Some((g, _)) = ici { let _ = voix.remove(g).await; }
    eclats.shutdown_all().await;
    p.appel_bot(None);
    r
}

pub async fn tourne(p: Arc<Partage>) {
    let mut change = p.jeton.subscribe();
    let mut attente = 5;
    loop {
        let jeton = change.borrow_and_update().clone();
        if jeton.is_empty() { *p.statut.lock() = Statut { etape: "jeton", ..Default::default() }; if change.changed().await.is_err() { return } continue }
        *p.statut.lock() = Statut { etape: "connexion", ..Default::default() };
        let debut = std::time::Instant::now();
        let r = session(p.clone(), &jeton).await;
        if debut.elapsed().as_secs() > 60 { attente = 5 }
        if let Err(e) = r {
            let m = explique(&e);
            p.note(format!("Discord : {e}"));
            let refuse = m.starts_with("Discord refuse");
            *p.statut.lock() = Statut { etape: "erreur", message: m, ..Default::default() };
            if refuse { if change.changed().await.is_err() { return } continue } // inutile d'insister : il faut un autre jeton
        }
        tokio::select! { _ = tokio::time::sleep(Duration::from_secs(attente)) => attente = (attente * 2).min(120), _ = change.changed() => attente = 5 }
    }
}
