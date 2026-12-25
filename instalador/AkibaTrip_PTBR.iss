; Instalador da tradução PT-BR de Akiba's Trip: Undead & Undressed
; Compilar: ISCC.exe AkibaTrip_PTBR.iss
;   (antes: ferramentas\build_instalador.py, ferramentas\build_imagens_instalador.py e compilar patcher\AkibaPTBR.cs)

#define AppVer "1.0"
#define Repo "AkibasTrip-UU-PTBR"

[Setup]
AppId={{95C2E832-6B29-46D9-A02A-AD52C7338E3A}
AppName=Akiba's Trip: Undead & Undressed - Tradução PT-BR
AppVersion={#AppVer}
AppVerName=Akiba's Trip: Undead & Undressed - Tradução PT-BR {#AppVer}
AppPublisher=Flash21
DefaultDirName={code:GetGameDir}
AppendDefaultDirName=no
DirExistsWarning=no
DisableProgramGroupPage=yes
UsePreviousAppDir=no
DisableWelcomePage=no
DisableDirPage=yes
DisableReadyPage=no
UninstallFilesDir={app}\PTBR_Traducao
UninstallDisplayName=Akiba's Trip: Undead & Undressed - Tradução PT-BR
PrivilegesRequired=admin
WizardStyle=modern
WizardImageFile=imagens\wizard.bmp
WizardSmallImageFile=imagens\wizard_pequena.bmp
SetupIconFile=imagens\icone.ico
UninstallDisplayIcon={uninstallexe}
Compression=lzma2/max
SolidCompression=yes
OutputDir=saida
OutputBaseFilename=AkibasTrip_Traducao_PTBR_v{#AppVer}
ShowLanguageDialog=no

[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Messages]
WelcomeLabel2=Este assistente vai instalar a tradução completa para português do Brasil de Akiba's Trip: Undead & Undressed (versão Steam), incluindo a rota da Kati (DLC).%n%nFeche o jogo antes de continuar.
FinishedHeadingLabel=Tradução instalada!
FinishedLabel=A tradução PT-BR de Akiba's Trip: Undead & Undressed foi aplicada. É só abrir o jogo pela Steam.%n%nSe a Steam restaurar os arquivos do jogo, basta executar este instalador de novo.
FinishedLabelNoIcons=A tradução PT-BR de Akiba's Trip: Undead & Undressed foi aplicada. É só abrir o jogo pela Steam.%n%nSe a Steam restaurar os arquivos do jogo, basta executar este instalador de novo.
BeveledLabel=Tradução PT-BR: Flash21

[Files]
; cópias temporárias usadas para aplicar a tradução antes de instalar qualquer coisa
Source: "patcher\AkibaPTBR.exe"; DestDir: "{tmp}"; Flags: dontcopy
Source: "payload\payload.bin"; DestDir: "{tmp}"; Flags: dontcopy
Source: "payload\prologo_ptbr.mp4"; DestDir: "{tmp}"; Flags: dontcopy nocompression
Source: "imagens\creditos.bmp"; DestDir: "{tmp}"; Flags: dontcopy
; cópias que ficam na pasta do jogo (desinstalação)
Source: "patcher\AkibaPTBR.exe"; DestDir: "{app}\PTBR_Traducao"; Flags: ignoreversion
Source: "LEIAME.txt"; DestDir: "{app}\PTBR_Traducao"; Flags: ignoreversion isreadme

[UninstallDelete]
Type: filesandordirs; Name: "{app}\PTBR_Traducao"

[Code]
const
  GAMEDIR = 'Akiba''s Trip Undead & Undressed';
  GAMEEXE = 'AkibaUU.exe';
var
  ExePage: TInputFileWizardPage;
  StatusLabel: TNewStaticText;

function JogoEm(Dir: String): Boolean;
begin
  Result := FileExists(AddBackslash(Dir) + GAMEEXE) and FileExists(AddBackslash(Dir) + 'volume.dat');
end;

function SteamLibDir(Lib: String): String;
begin
  Result := AddBackslash(Lib) + 'steamapps\common\' + GAMEDIR;
end;

// procura nas bibliotecas da Steam e em caminhos comuns de todas as unidades
function BuscaJogo: String;
var
  Steam, Line, P: String;
  Lines: TArrayOfString;
  I, A, B: Integer;
  L: Char;
begin
  Result := '';
  if not RegQueryStringValue(HKCU, 'Software\Valve\Steam', 'SteamPath', Steam) then
    if not RegQueryStringValue(HKLM, 'SOFTWARE\WOW6432Node\Valve\Steam', 'InstallPath', Steam) then
      Steam := '';
  StringChangeEx(Steam, '/', '\', True);
  if (Steam <> '') and JogoEm(SteamLibDir(Steam)) then begin
    Result := SteamLibDir(Steam); exit;
  end;
  if (Steam <> '') and LoadStringsFromFile(AddBackslash(Steam) + 'steamapps\libraryfolders.vdf', Lines) then
    for I := 0 to GetArrayLength(Lines) - 1 do begin
      Line := Trim(Lines[I]);
      if Pos('"path"', Line) = 1 then begin
        P := Copy(Line, 7, Length(Line));
        A := Pos('"', P);
        if A > 0 then begin
          P := Copy(P, A + 1, Length(P));
          B := Pos('"', P);
          if B > 0 then begin
            P := Copy(P, 1, B - 1);
            StringChangeEx(P, '\\', '\', True);
            if JogoEm(SteamLibDir(P)) then begin
              Result := SteamLibDir(P); exit;
            end;
          end;
        end;
      end;
    end;
  for I := Ord('C') to Ord('Z') do begin
    L := Chr(I);
    if not DirExists(L + ':\') then continue;
    if JogoEm(SteamLibDir(L + ':\Program Files (x86)\Steam')) then Result := SteamLibDir(L + ':\Program Files (x86)\Steam')
    else if JogoEm(SteamLibDir(L + ':\Program Files\Steam')) then Result := SteamLibDir(L + ':\Program Files\Steam')
    else if JogoEm(SteamLibDir(L + ':\SteamLibrary')) then Result := SteamLibDir(L + ':\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Steam')) then Result := SteamLibDir(L + ':\Steam')
    else if JogoEm(SteamLibDir(L + ':\Games\SteamLibrary')) then Result := SteamLibDir(L + ':\Games\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Games\Steam')) then Result := SteamLibDir(L + ':\Games\Steam')
    else if JogoEm(SteamLibDir(L + ':\Jogos\SteamLibrary')) then Result := SteamLibDir(L + ':\Jogos\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Jogos\Steam')) then Result := SteamLibDir(L + ':\Jogos\Steam');
    if Result <> '' then exit;
  end;
end;

function GetGameDir(Param: String): String;
begin
  Result := BuscaJogo;
  if Result = '' then Result := ExpandConstant('{commonpf32}\Steam\steamapps\common\') + GAMEDIR;
end;

procedure AtualizaStatus(Achou: Boolean);
begin
  if Achou then
    StatusLabel.Caption := 'Jogo encontrado automaticamente. Confira o caminho acima e clique em Avançar.'
  else
    StatusLabel.Caption := 'Não encontrei o jogo automaticamente. Clique em Procurar e selecione o "' + GAMEEXE + '".';
end;

procedure BuscaClick(Sender: TObject);
var
  D: String;
begin
  StatusLabel.Caption := 'Procurando...';
  D := BuscaJogo;
  if D <> '' then ExePage.Values[0] := AddBackslash(D) + GAMEEXE;
  AtualizaStatus(D <> '');
end;

procedure FaixaCreditos(Pagina: TNewNotebookPage; Texto: TNewStaticText);
var
  Img: TBitmapImage;
begin
  Img := TBitmapImage.Create(WizardForm);
  Img.Parent := Pagina;
  Img.Stretch := True;
  Img.Left := Texto.Left;
  Img.Width := Texto.Width;
  Img.Height := Img.Width * 120 div 760;
  Img.Top := Pagina.Height - Img.Height - ScaleY(14);
  Img.Bitmap.LoadFromFile(ExpandConstant('{tmp}\creditos.bmp'));
  if Texto.Top + Texto.Height > Img.Top - ScaleY(6) then
    Texto.Height := Img.Top - ScaleY(6) - Texto.Top;
end;

procedure AbreApoio(Sender: TObject);
var
  Err: Integer;
begin
  ShellExecAsOriginalUser('open', 'https://livepix.gg/flash21', '', '', SW_SHOWNORMAL, ewNoWait, Err);
end;

procedure AbreRepo(Sender: TObject);
var
  Err: Integer;
begin
  ShellExecAsOriginalUser('open', 'https://github.com/Flash2021/{#Repo}', '', '', SW_SHOWNORMAL, ewNoWait, Err);
end;

function CriaLink(Y: Integer; Texto: String): TNewStaticText;
begin
  Result := TNewStaticText.Create(WizardForm);
  Result.Parent := WizardForm.FinishedPage;
  Result.Left := WizardForm.FinishedLabel.Left;
  Result.Top := Y;
  Result.Caption := Texto;
  Result.Font.Color := clBlue;
  Result.Font.Style := [fsUnderline];
  Result.Cursor := crHand;
end;

procedure LinksApoio;
var
  Y: Integer;
  L: TNewStaticText;
begin
  { logo acima da faixa de créditos (mesma conta de FaixaCreditos) }
  Y := WizardForm.FinishedPage.Height - (WizardForm.FinishedLabel.Width * 120 div 760) - ScaleY(14) - ScaleY(8) - ScaleY(34);
  L := CriaLink(Y, 'Apoie o tradutor (opcional): livepix.gg/flash21');
  L.OnClick := @AbreApoio;
  L := CriaLink(Y + ScaleY(17), 'Arquivos da tradução no GitHub');
  L.OnClick := @AbreRepo;
  if WizardForm.FinishedLabel.Top + WizardForm.FinishedLabel.Height > Y - ScaleY(6) then
    WizardForm.FinishedLabel.Height := Y - ScaleY(6) - WizardForm.FinishedLabel.Top;
end;

procedure InitializeWizard;
var
  D: String;
  Btn: TNewButton;
begin
  ExtractTemporaryFile('creditos.bmp');
  FaixaCreditos(WizardForm.WelcomePage, WizardForm.WelcomeLabel2);
  FaixaCreditos(WizardForm.FinishedPage, WizardForm.FinishedLabel);
  LinksApoio;
  WizardForm.BeveledLabel.Font.Color := $8C3A22;
  WizardForm.BeveledLabel.Font.Style := [fsBold];
  ExePage := CreateInputFilePage(wpWelcome, 'Localizar o jogo',
    'Selecione o executável de Akiba''s Trip: Undead & Undressed.',
    'Selecione o arquivo "' + GAMEEXE + '" que fica na pasta do jogo.' + #13#10 +
    'Na Steam: clique com o botão direito no jogo > Gerenciar > Ver arquivos locais.');
  ExePage.Add('Executável do jogo:', 'Akiba''s Trip|' + GAMEEXE + '|Executáveis (*.exe)|*.exe', '.exe');
  Btn := TNewButton.Create(ExePage);
  Btn.Parent := ExePage.Surface;
  Btn.Caption := 'Busca automática';
  Btn.Width := ScaleX(140);
  Btn.Height := WizardForm.NextButton.Height;
  Btn.Top := ExePage.Edits[0].Top + ExePage.Edits[0].Height + ScaleY(12);
  Btn.Left := 0;
  Btn.OnClick := @BuscaClick;
  StatusLabel := TNewStaticText.Create(ExePage);
  StatusLabel.Parent := ExePage.Surface;
  StatusLabel.Top := Btn.Top + Btn.Height + ScaleY(10);
  StatusLabel.Left := 0;
  StatusLabel.Width := ExePage.SurfaceWidth;
  StatusLabel.AutoSize := False;
  StatusLabel.WordWrap := True;
  StatusLabel.Height := ScaleY(40);
  D := BuscaJogo;
  if D <> '' then ExePage.Values[0] := AddBackslash(D) + GAMEEXE;
  AtualizaStatus(D <> '');
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  Exe, Dir: String;
begin
  Result := True;
  if CurPageID = ExePage.ID then begin
    Exe := Trim(ExePage.Values[0]);
    Dir := ExtractFileDir(Exe);
    if (Exe = '') or not FileExists(Exe) then begin
      MsgBox('Selecione o arquivo "' + GAMEEXE + '".', mbError, MB_OK);
      Result := False;
    end else if CompareText(ExtractFileName(Exe), GAMEEXE) <> 0 then begin
      MsgBox('O arquivo escolhido não é o "' + GAMEEXE + '".' + #13#10 +
             'Selecione o executável que fica na pasta do jogo.', mbError, MB_OK);
      Result := False;
    end else if not FileExists(AddBackslash(Dir) + 'volume.dat') then begin
      MsgBox('Não encontrei o arquivo "volume.dat" junto do executável escolhido.', mbError, MB_OK);
      Result := False;
    end else begin
      WizardForm.DirEdit.Text := Dir;
      if FileExists(AddBackslash(Dir) + 'SRLx32.dll') or FileExists(AddBackslash(Dir) + 'BRFlag.dll') then
        SuppressibleMsgBox('Parece que há outra tradução (antiga) nesta pasta (SRLx32.dll / BRFlag.dll).' + #13#10 +
               'Ela pode sobrepor os textos desta tradução. Recomendo removê-la e usar' + #13#10 +
               '"Verificar integridade dos arquivos" na Steam antes de continuar.', mbInformation, MB_OK, IDOK);
    end;
  end;
end;

function MensagemErro(Code: Integer): String;
begin
  case Code of
    2: Result := 'O arquivo "volume.dat" desta pasta não é válido.';
    3: Result := 'Os arquivos do jogo nesta pasta não são os esperados (outra versão do jogo ou outra tradução instalada). ' +
                 'Nada foi alterado.' + #13#10#13#10 + 'Na Steam, use "Verificar integridade dos arquivos" no jogo e execute o instalador de novo.';
    4: Result := 'Não foi possível abrir os arquivos do jogo. Feche o jogo e tente de novo.';
    6: Result := 'O pacote da tradução está corrompido. Baixe o instalador novamente.';
  else
    Result := 'Erro inesperado ao aplicar a tradução (código ' + IntToStr(Code) + ').';
  end;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Code: Integer;
begin
  Result := '';
  ExtractTemporaryFile('AkibaPTBR.exe');
  ExtractTemporaryFile('payload.bin');
  ExtractTemporaryFile('prologo_ptbr.mp4');
  if not Exec(ExpandConstant('{tmp}\AkibaPTBR.exe'),
              'instalar "' + WizardDirValue + '" "' + ExpandConstant('{tmp}\payload.bin') + '" "' + ExpandConstant('{tmp}\prologo_ptbr.mp4') + '"',
              '', SW_HIDE, ewWaitUntilTerminated, Code) then
    Result := 'Não foi possível executar o aplicador da tradução.'
  else if Code <> 0 then
    Result := MensagemErro(Code);
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Code: Integer;
begin
  if CurUninstallStep = usUninstall then
    repeat
      Exec(ExpandConstant('{app}\PTBR_Traducao\AkibaPTBR.exe'), 'desinstalar "' + ExpandConstant('{app}') + '"',
           '', SW_HIDE, ewWaitUntilTerminated, Code);
      if Code <> 4 then break;
    until MsgBox('Não foi possível restaurar os arquivos do jogo porque estão em uso.' + #13#10 +
                 'Feche o jogo e clique em OK para tentar de novo.', mbError, MB_OKCANCEL) <> IDOK;
end;
