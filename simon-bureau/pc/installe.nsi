; L'installateur : tout dans le dossier de l'utilisateur, aucun droit d'administrateur demandé.   makensis -DEXE=… -DSORTIE=… -DICONE=… -DVOLET=… pc/installe.nsi
Target amd64-unicode
!include "MUI2.nsh"
Name "Simon"
OutFile "${SORTIE}"
InstallDir "$LOCALAPPDATA\Programs\Simon"
InstallDirRegKey HKCU "Software\Simon" "Dossier"
RequestExecutionLevel user
SetCompressor /SOLID lzma
ManifestDPIAware true
BrandingText " "
VIProductVersion "1.1.0.0"
VIAddVersionKey /LANG=1036 "ProductName" "Simon"
VIAddVersionKey /LANG=1036 "FileDescription" "Installation de Simon, la peluche qui danse"
VIAddVersionKey /LANG=1036 "FileVersion" "1.1.0"
VIAddVersionKey /LANG=1036 "ProductVersion" "1.1.0"
VIAddVersionKey /LANG=1036 "LegalCopyright" ""
!define MUI_ICON "${ICONE}"
!define MUI_UNICON "${ICONE}"
!define MUI_ABORTWARNING
!define MUI_WELCOMEFINISHPAGE_BITMAP "${VOLET}"
!define MUI_COMPONENTSPAGE_NODESC
!define MUI_FINISHPAGE_TITLE "Simon est prêt"
!define MUI_FINISHPAGE_TEXT "Attrape-le avec la souris pour le mettre où tu veux.$\r$\n$\r$\nClic droit sur lui : les danses, ta musique, qui danse, les réglages."
!define MUI_FINISHPAGE_RUN "$INSTDIR\Simon.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Le faire danser tout de suite"
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "French"
!define DES "Software\Microsoft\Windows\CurrentVersion\Uninstall\Simon"
Section "Simon" PRINCIPAL
  SectionIn RO
  SetOutPath "$INSTDIR"
  IfFileExists "$INSTDIR\Simon.exe" 0 +2
  ExecWait '"$INSTDIR\Simon.exe" --quitter'
  File "/oname=Simon.exe" "${EXE}"
  WriteUninstaller "$INSTDIR\Desinstaller.exe"
  CreateShortcut "$SMPROGRAMS\Simon.lnk" "$INSTDIR\Simon.exe"
  WriteRegStr HKCU "Software\Simon" "Dossier" "$INSTDIR"
  WriteRegStr HKCU "${DES}" "DisplayName" "Simon"
  WriteRegStr HKCU "${DES}" "DisplayVersion" "1.1.0"
  WriteRegStr HKCU "${DES}" "DisplayIcon" "$INSTDIR\Simon.exe"
  WriteRegStr HKCU "${DES}" "UninstallString" '"$INSTDIR\Desinstaller.exe"'
  WriteRegStr HKCU "${DES}" "QuietUninstallString" '"$INSTDIR\Desinstaller.exe" /S'
  WriteRegDWORD HKCU "${DES}" "NoModify" 1
  WriteRegDWORD HKCU "${DES}" "NoRepair" 1
  SectionGetSize ${PRINCIPAL} $0
  WriteRegDWORD HKCU "${DES}" "EstimatedSize" $0
SectionEnd
Section "Une icône sur le bureau"
  CreateShortcut "$DESKTOP\Simon.lnk" "$INSTDIR\Simon.exe"
SectionEnd
Section "Lancer Simon quand le PC s'allume"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "Simon" '"$INSTDIR\Simon.exe" --demarrage'
  DeleteRegValue HKCU "Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\Run" "Simon"
SectionEnd
Section "Uninstall"
  ExecWait '"$INSTDIR\Simon.exe" --quitter'
  Delete "$INSTDIR\Simon.exe"
  Delete "$INSTDIR\Desinstaller.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\Simon.lnk"
  Delete "$DESKTOP\Simon.lnk"
  Delete "$LOCALAPPDATA\Simon\musiques\*.pcm"
  RMDir "$LOCALAPPDATA\Simon\musiques"
  RMDir "$LOCALAPPDATA\Simon"
  Delete "$APPDATA\Simon\reglages.ini"
  RMDir "$APPDATA\Simon"
  DeleteRegValue HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "Simon"
  DeleteRegKey HKCU "${DES}"
  DeleteRegKey HKCU "Software\Simon"
SectionEnd
