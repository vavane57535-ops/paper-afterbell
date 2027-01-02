//! Met les dessins dans l'exe (un seul fichier à donner aux potes) et, pour Windows, l'icône et le manifeste.
use std::{env, fs, path::Path, process::Command};
fn main() {
    let sortie = env::var("OUT_DIR").unwrap();
    let racine = env::var("CARGO_MANIFEST_DIR").unwrap();
    println!("cargo:rerun-if-changed=assets");
    let mut code = String::from("pub static FICHIERS: &[(&str, &[u8])] = &[\n");
    let mut dossiers: Vec<_> = fs::read_dir(Path::new(&racine).join("assets/persos")).unwrap().map(|e| e.unwrap().path()).collect();
    dossiers.sort();
    for d in dossiers {
        let mut f: Vec<_> = fs::read_dir(&d).unwrap().map(|e| e.unwrap().path()).collect();
        f.sort();
        for p in f {
            let nom = format!("{}/{}", d.file_name().unwrap().to_str().unwrap(), p.file_name().unwrap().to_str().unwrap());
            code += &format!("(\"{nom}\", include_bytes!(r\"{}\")),\n", p.display());
        }
    }
    fs::write(Path::new(&sortie).join("fichiers.rs"), code + "];\n").unwrap();
    if env::var("CARGO_CFG_TARGET_OS").as_deref() == Ok("windows") {
        let obj = Path::new(&sortie).join("ressources.o");
        let ok = Command::new("x86_64-w64-mingw32-windres").args(["-I", &format!("{racine}/assets"), &format!("{racine}/assets/app.rc"), "-O", "coff", "-o"]).arg(&obj).status().map(|s| s.success()).unwrap_or(false);
        if ok { println!("cargo:rustc-link-arg-bins={}", obj.display()) } else { println!("cargo:warning=windres absent : exe sans icône") }
    }
}
