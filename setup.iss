; setup.iss
; Script do Inno Setup para gerar o instalador do LeadHunter.
; Download gratuito: https://jrsoftware.org/isdl.php
;
; Como usar:
; 1. Gere o .exe com: pyinstaller leadhunter.spec
; 2. Abra este arquivo no Inno Setup Compiler
; 3. Clique em Build > Compile
; 4. O instalador será gerado em: instalador\LeadHunter_Setup.exe

#define AppName      "LeadHunter"
#define AppVersion   "2.1"
#define AppPublisher "Gabriel Barcellos"
#define AppURL       "https://github.com/Gbarcellosa"
#define AppExeName   "LeadHunter.exe"
#define BuildDir     "dist\LeadHunter"

[Setup]
AppId={{8F3A2D1E-4B7C-4F9A-B2E5-1D6C8A3F9B2E}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL={#AppURL}
AppSupportURL={#AppURL}
AppUpdatesURL={#AppURL}
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
OutputDir=instalador
OutputBaseFilename=LeadHunter_Setup_v{#AppVersion}
SetupIconFile=
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
DisableProgramGroupPage=yes
UninstallDisplayName={#AppName}
UninstallDisplayIcon={app}\{#AppExeName}

; Aparência
WizardImageFile=compiler:WizModernImage.bmp
WizardSmallImageFile=compiler:WizModernSmallImage.bmp

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon";    Description: "Criar ícone na Área de Trabalho"; GroupDescription: "Ícones adicionais:"
Name: "quicklaunchicon"; Description: "Criar ícone na Barra de Tarefas";  GroupDescription: "Ícones adicionais:"; Flags: unchecked

[Files]
Source: "{#BuildDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#AppName}";          Filename: "{app}\{#AppExeName}"
Name: "{group}\Desinstalar {#AppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}";    Filename: "{app}\{#AppExeName}"; Tasks: desktopicon
Name: "{userappdata}\Microsoft\Internet Explorer\Quick Launch\{#AppName}"; Filename: "{app}\{#AppExeName}"; Tasks: quicklaunchicon

[Run]
Filename: "{app}\{#AppExeName}"; Description: "Abrir {#AppName} agora"; Flags: nowait postinstall skipifsilent

; Preservamos o banco do usuário ao desinstalar. Os leads ficam em %APPDATA%\LeadHunter.

[Messages]
WelcomeLabel1=Bem-vindo ao instalador do [name]!
WelcomeLabel2=Este assistente irá instalar o [name/ver] no seu computador.%n%nO LeadHunter é uma ferramenta de prospecção inteligente de clientes via OpenStreetMap.%n%nClique em Avançar para continuar.
FinishedHeadingLabel=Instalação concluída!
FinishedLabel=O [name] foi instalado com sucesso.%n%nClique em Concluir para fechar este assistente.
