//! Met les persos dans l'exe (un seul fichier à donner aux potes) et, pour Windows, l'icône et le manifeste.
use std::{env, fs, path::{Path, PathBuf}, process::Command};
fn liste(d: &Path) -> Vec<PathBuf> { let mut v: Vec<_> = fs::read_dir(d).into_iter().flatten().map(|e| e.unwrap().path()).collect(); v.sort(); v }
fn main() {
    let sortie = env::var("OUT_DIR").unwrap();
    let racine = env::var("CARGO_MANIFEST_DIR").unwrap();
    println!("cargo:rerun-if-changed=assets");
    let (mut paquets, mut vignettes) = (String::new(), String::new());
    for p in liste(&Path::new(&racine).join("assets/persos")) {
        let nom = p.file_stem().unwrap().to_str().unwrap().to_string();
        if p.extension().is_some_and(|e| e == "grv") { paquets += &format!("include_bytes!(r\"{}\"),\n", p.display()) }
        if p.is_dir() { for v in liste(&p) { vignettes += &format!("(\"{nom}/{}\", include_bytes!(r\"{}\")),\n", v.file_stem().unwrap().to_str().unwrap(), v.display()) } }
    }
    let (mut cadres, mut volants) = (String::new(), String::new());
    for p in liste(&Path::new(&racine).join("assets/cadres")) { if p.extension().is_some_and(|e| e == "webp") { cadres += &format!("(\"{}\", include_bytes!(r\"{}\"), include_bytes!(r\"{}\")),\n", p.file_stem().unwrap().to_str().unwrap(), p.with_extension("json").display(), p.display()) } }
    for p in liste(&Path::new(&racine).join("assets/volants")) { volants += &format!("(\"{}\", include_bytes!(r\"{}\")),\n", p.file_stem().unwrap().to_str().unwrap(), p.display()) }
    fs::write(Path::new(&sortie).join("fichiers.rs"), format!("pub static CADRES: &[(&str, &[u8], &[u8])] = &[\n{cadres}];\npub static VOLANTS: &[(&str, &[u8])] = &[\n{volants}];\nstatic PAQUETS: &[&[u8]] = &[\n{paquets}];\nstatic VIGNETTES: &[(&str, &[u8])] = &[\n{vignettes}];\n")).unwrap();
    if env::var("CARGO_CFG_TARGET_OS").as_deref() == Ok("windows") {
        let obj = Path::new(&sortie).join("ressources.o");
        let ok = Command::new("x86_64-w64-mingw32-windres").args(["-I", &format!("{racine}/assets"), &format!("{racine}/assets/app.rc"), "-O", "coff", "-o"]).arg(&obj).status().map(|s| s.success()).unwrap_or(false);
        if ok { println!("cargo:rustc-link-arg-bins={}", obj.display()) } else { println!("cargo:warning=windres absent : exe sans icône") }
        // le décodeur vidéo est en C++ : sa bibliothèque va dans l'exe, pas dans une DLL à côté.
        // L'éditeur de liens prend la première trouvée : on lui montre d'abord un dossier où il n'y a que la version à intégrer.
        let d = Path::new(&sortie).join("statique");
        fs::create_dir_all(&d).unwrap();
        for n in ["libstdc++.a", "libwinpthread.a"] {
            let o = Command::new("x86_64-w64-mingw32-g++").arg(format!("-print-file-name={n}")).output().expect("x86_64-w64-mingw32-g++");
            fs::copy(String::from_utf8(o.stdout).unwrap().trim(), d.join(n)).expect(n);
        }
        println!("cargo:rustc-link-search=native={}", d.display());
    }
}
