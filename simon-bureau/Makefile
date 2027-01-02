# Compile le logiciel Windows depuis Linux. « make » : le programme ; « make installateur » : son installateur ; « make atelier » : l'outil de vérification des danses.
CXX = x86_64-w64-mingw32-g++-posix
RES = x86_64-w64-mingw32-windres
O ?= build
DRAP = -std=c++20 -O2 -ffunction-sections -fdata-sections -fno-strict-aliasing -msse3 -DUNICODE -D_UNICODE -DWINVER=0x0A00 -D_WIN32_WINNT=0x0A00 -Wall -Wextra -Wno-cast-function-type -Wno-unknown-pragmas -Wno-misleading-indentation -Wno-missing-field-initializers
LIE = -static -s -Wl,--gc-sections -Wl,--dynamicbase,--nxcompat,--high-entropy-va
tout: $(O)/Simon.exe
# les musiques des vidéos ne sont pas dans le dépôt : MUSIQUES=dossier (trio, duo, bras, lune, cavalier, eggman, lover, toktok, randy : .ogg) les ajoute au programme
$(O)/simon.o: res/simon.rc res/simon.manifest res/simon.ico $(wildcard res/*.peluche) res/simon.danses res/portraits.bin res/defaut.ogg $(wildcard $(MUSIQUES)/*.ogg)
	@mkdir -p $(O); $(RES) $(if $(MUSIQUES),-DAVEC_MUSIQUES -I $(MUSIQUES)) -I res $< -O coff -o $@
$(O)/Simon.exe: $(addprefix $(O)/,principal.o appli.o panneau.o reglages.o danses.o son.o tempo.o corps.o rendu.o simon.o)
	$(CXX) $(LIE) -mwindows -municode -o $@ $^ -lole32 -luuid -ldwmapi -lshell32 -lgdi32 -luser32 -ladvapi32 -lmfuuid
installateur: $(O)/Simon.exe
	cd $(O) && LC_ALL=C.UTF-8 makensis -V2 -NOCD -INPUTCHARSET UTF8 -DEXE=Simon.exe -DICONE=$(abspath res/simon.ico) -DVOLET=$(abspath res/volet.bmp) "-DSORTIE=Installer Simon.exe" $(abspath pc/installe.nsi)
atelier: $(O)/atelier.exe
$(O)/%.o: src/%.cpp $(wildcard src/*.h) Makefile
	@mkdir -p $(O); $(CXX) $(DRAP) -c $< -o $@
$(O)/%.o: test/%.cpp $(wildcard src/*.h) Makefile
	@mkdir -p $(O); $(CXX) $(DRAP) -c $< -o $@
$(O)/atelier.exe: $(O)/atelier.o $(O)/corps.o $(O)/rendu.o
	$(CXX) $(LIE) -o $@ $^ -lole32 -luuid
