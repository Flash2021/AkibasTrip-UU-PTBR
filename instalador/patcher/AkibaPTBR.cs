// Aplicador da tradução PT-BR de Akiba's Trip: Undead & Undressed.
// Não depende da versão do .exe: acrescenta arquivos ao volume.dat (append + reindexação) e troca o
// "LOADING" do .exe localizando o trecho pelo conteúdo (se não achar, ignora).
// Uso:  AkibaPTBR.exe instalar    "<pasta do jogo>" "<payload.bin>" ["<prologo.mp4>"]
//       AkibaPTBR.exe desinstalar "<pasta do jogo>"
//       AkibaPTBR.exe verificar   "<pasta do jogo>" "<payload.bin>"   (só confere, não altera nada)
// Códigos de saída: 0 ok | 2 volume.dat ausente/inválido | 3 arquivos originais diferentes (outra versão)
//                   4 arquivo em uso (jogo aberto?) | 5 erro inesperado | 6 pacote corrompido | 7 sem backup
using System;
using System.Collections.Generic;
using System.IO;
using System.Security.Cryptography;

static class AkibaPTBR
{
    const uint MAGIC = 0xFADEBABE;
    const long ALIGN = 0x800;
    const string PASTA = "PTBR_Traducao";
    const string BAK = "indice_original.bak";

    class Fail : Exception { public int Code; public Fail(int c, string m) : base(m) { Code = c; } }

    class Entry { public uint Hash, Usize, Csize; public byte[] Sha1; public long DataPos; }

    static uint BE(byte[] b, int o) { return (uint)(b[o] << 24 | b[o + 1] << 16 | b[o + 2] << 8 | b[o + 3]); }
    static void PutBE(byte[] b, int o, uint v) { b[o] = (byte)(v >> 24); b[o + 1] = (byte)(v >> 16); b[o + 2] = (byte)(v >> 8); b[o + 3] = (byte)v; }

    static void ReadExact(Stream s, byte[] buf, int len)
    {
        int got = 0;
        while (got < len) { int r = s.Read(buf, got, len - got); if (r <= 0) throw new Fail(2, "volume.dat truncado"); got += r; }
    }

    // lê cabeçalho + índice (primeiros 'base' bytes)
    static byte[] ReadHead(FileStream f, out uint n, out uint bas)
    {
        var h = new byte[20];
        f.Seek(0, SeekOrigin.Begin); ReadExact(f, h, 20);
        if (BE(h, 0) != MAGIC) throw new Fail(2, "volume.dat inválido");
        n = BE(h, 4); bas = BE(h, 12);
        if (bas < 20 + n * 24 || bas > f.Length) throw new Fail(2, "índice inválido");
        var head = new byte[bas];
        f.Seek(0, SeekOrigin.Begin); ReadExact(f, head, (int)bas);
        return head;
    }

    static Dictionary<uint, int> IndexByHash(byte[] head, uint n)
    {
        var d = new Dictionary<uint, int>();
        for (int i = 0; i < n; i++) d[BE(head, 20 + i * 24)] = 20 + i * 24;
        return d;
    }

    static List<Entry> ReadPayload(string path, out FileStream ps)
    {
        ps = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.Read);
        var r = new BinaryReader(ps);
        if (new string(r.ReadChars(4)) != "AKPT" || r.ReadUInt32() != 1) throw new Fail(6, "pacote inválido");
        int count = r.ReadInt32();
        var list = new List<Entry>();
        for (int i = 0; i < count; i++)
        {
            var e = new Entry { Hash = r.ReadUInt32(), Usize = r.ReadUInt32(), Csize = r.ReadUInt32(), Sha1 = r.ReadBytes(20) };
            e.DataPos = ps.Position;
            ps.Seek(e.Csize, SeekOrigin.Current);
            if (ps.Position > ps.Length) throw new Fail(6, "pacote truncado");
            list.Add(e);
        }
        return list;
    }

    static string Hex(byte[] b) { return BitConverter.ToString(b).Replace("-", ""); }

    // Se existe backup e o volume.dat atual é "original + nosso patch", devolve ao original.
    // Se o volume.dat foi trocado (ex.: Steam atualizou/verificou), o backup está velho: só apaga.
    static string RestoreIfOurs(FileStream f, string bakPath)
    {
        if (!File.Exists(bakPath)) return "sem backup";
        byte[] b = File.ReadAllBytes(bakPath);
        if (b.Length < 16 || b[0] != 'A' || b[1] != 'K' || b[2] != 'B' || b[3] != 'K') { File.Delete(bakPath); return "backup inválido descartado"; }
        long origSize = BitConverter.ToInt64(b, 4);
        int hl = BitConverter.ToInt32(b, 12);
        var oldHead = new byte[hl]; Array.Copy(b, 16, oldHead, 0, hl);
        uint n, bas;
        byte[] cur = ReadHead(f, out n, out bas);
        bool same = cur.Length == oldHead.Length && f.Length >= origSize && BE(oldHead, 4) == n;
        if (same)
        {
            // toda entrada que o patch não altera precisa continuar idêntica
            for (int i = 0; i < n && same; i++)
            {
                int o = 20 + i * 24;
                bool igual = true;
                for (int k = 0; k < 24; k++) if (cur[o + k] != oldHead[o + k]) { igual = false; break; }
                if (!igual)
                {
                    // entrada alterada: só é aceitável se apontar para dados acrescentados depois do fim original
                    long off = BE(cur, o + 4) + (long)bas;
                    if (BE(cur, o) != BE(oldHead, o) || off < origSize) same = false;
                }
            }
        }
        if (!same) { File.Delete(bakPath); return "volume.dat já não é o mesmo; backup antigo descartado"; }
        f.Seek(0, SeekOrigin.Begin); f.Write(oldHead, 0, oldHead.Length);
        f.SetLength(origSize); f.Flush(true);
        File.Delete(bakPath);
        return "restaurado";
    }

    static void Verify(FileStream f, List<Entry> pay)
    {
        uint n, bas;
        byte[] head = ReadHead(f, out n, out bas);
        var idx = IndexByHash(head, n);
        int bad = 0;
        using (var sha = SHA1.Create())
        {
            foreach (var e in pay)
            {
                int o;
                if (!idx.TryGetValue(e.Hash, out o)) { bad++; continue; }
                long off = BE(head, o + 4) + (long)bas, end = BE(head, o + 16) + (long)bas;
                if (end < off || end > f.Length) { bad++; continue; }
                var buf = new byte[end - off];
                f.Seek(off, SeekOrigin.Begin); ReadExact(f, buf, buf.Length);
                if (Hex(sha.ComputeHash(buf)) != Hex(e.Sha1)) bad++;
            }
        }
        if (bad > 0) throw new Fail(3, bad + " arquivo(s) do jogo diferentes do esperado");
    }

    static void Install(string game, string payload)
    {
        string vol = Path.Combine(game, "volume.dat");
        if (!File.Exists(vol)) throw new Fail(2, "volume.dat não encontrado");
        string dir = Path.Combine(game, PASTA); Directory.CreateDirectory(dir);
        string bakPath = Path.Combine(dir, BAK);
        FileStream ps;
        var pay = ReadPayload(payload, out ps);
        using (ps)
        using (var f = new FileStream(vol, FileMode.Open, FileAccess.ReadWrite, FileShare.None))
        {
            Console.WriteLine(RestoreIfOurs(f, bakPath));   // reinstalação: volta ao original primeiro
            Verify(f, pay);                                  // só segue se os arquivos originais forem os esperados
            uint n, bas;
            byte[] head = ReadHead(f, out n, out bas);
            // backup no mesmo formato do vol_patch.py
            using (var bw = new BinaryWriter(File.Create(bakPath)))
            {
                bw.Write(new[] { (byte)'A', (byte)'K', (byte)'B', (byte)'K' });
                bw.Write((long)f.Length); bw.Write(head.Length); bw.Write(head);
            }
            var idx = IndexByHash(head, n);
            long end = f.Length;
            var buf = new byte[1 << 20];
            foreach (var e in pay)
            {
                long pos = (end + ALIGN - 1) / ALIGN * ALIGN;
                f.Seek(end, SeekOrigin.Begin);
                if (pos > end) f.Write(new byte[pos - end], 0, (int)(pos - end));
                ps.Seek(e.DataPos, SeekOrigin.Begin);
                long left = e.Csize;
                while (left > 0) { int k = (int)Math.Min(buf.Length, left); ReadExact(ps, buf, k); f.Write(buf, 0, k); left -= k; }
                end = pos + e.Csize;
                int o = idx[e.Hash];
                uint rel = (uint)(pos - bas);
                PutBE(head, o + 4, rel); PutBE(head, o + 8, e.Usize); PutBE(head, o + 12, 8); PutBE(head, o + 16, rel + e.Csize);
            }
            uint total = (uint)((end - bas + ALIGN - 1) / ALIGN * ALIGN);
            long fim = bas + (long)total;
            f.Seek(end, SeekOrigin.Begin);
            if (fim > end) f.Write(new byte[fim - end], 0, (int)(fim - end));
            PutBE(head, 16, total);
            f.Seek(0, SeekOrigin.Begin); f.Write(head, 0, head.Length);
            f.Flush(true);
            Console.WriteLine("aplicados " + pay.Count);
        }
    }

    // "LOADING " da tela preta de carregamento fica no próprio AkibaUU.exe, num espaço fixo de 12 bytes
    // (string + zeros, seguida de "."). Troca no lugar por "CARREGANDO " (11 letras + NUL), localizando
    // pelo conteúdo, não pelo endereço, para funcionar em qualquer versão do .exe que tenha o mesmo trecho.
    static readonly byte[] EXE_EN = System.Text.Encoding.ASCII.GetBytes("\0LOADING \0\0\0\0.\0\0\0");
    static readonly byte[] EXE_PT = System.Text.Encoding.ASCII.GetBytes("\0CARREGANDO \0.\0\0\0");

    static int Find(byte[] b, byte[] p)
    {
        int achado = -1;
        for (int i = 0; i + p.Length <= b.Length; i++)
        {
            int k = 0;
            while (k < p.Length && b[i + k] == p[k]) k++;
            if (k == p.Length) { if (achado >= 0) return -2; achado = i; }   // -2 = mais de uma ocorrência
        }
        return achado;
    }

    static string PatchExe(string game, bool traduzir)
    {
        string exe = Path.Combine(game, "AkibaUU.exe");
        if (!File.Exists(exe)) return "exe: não encontrado (ignorado)";
        byte[] b = File.ReadAllBytes(exe);
        byte[] de = traduzir ? EXE_EN : EXE_PT, para = traduzir ? EXE_PT : EXE_EN;
        int i = Find(b, de);
        if (i < 0)
            return Find(b, para) >= 0 ? "exe: já estava " + (traduzir ? "traduzido" : "original")
                                      : "exe: trecho não encontrado (ignorado)";
        using (var f = new FileStream(exe, FileMode.Open, FileAccess.ReadWrite, FileShare.None))
        {
            f.Seek(i, SeekOrigin.Begin); f.Write(para, 0, para.Length); f.Flush(true);
        }
        return "exe: " + (traduzir ? "traduzido" : "restaurado");
    }

    // Vídeo do prólogo: o texto em inglês faz parte da imagem, então o arquivo inteiro é trocado.
    // Só troca se o vídeo do jogo for o original da Steam; o original fica guardado em PTBR_Traducao.
    const string VIDEO = @"lang_us\movie\mov_110_prologue_win32.mp4";
    const string VIDEO_EN = "5F837186EBDD068C12B4E881B7518CB52E64B079";
    const string VIDEO_BAK = "prologo_original.mp4";
    const string VIDEO_PT = "prologo_ptbr.sha1";     // SHA-1 do vídeo que nós colocamos

    static string ShaArq(string p)
    {
        using (var sha = SHA1.Create()) using (var f = new FileStream(p, FileMode.Open, FileAccess.Read, FileShare.Read)) return Hex(sha.ComputeHash(f));
    }

    static string InstalaVideo(string game, string novo)
    {
        string dir = Path.Combine(game, PASTA), alvo = Path.Combine(game, VIDEO), bak = Path.Combine(dir, VIDEO_BAK), marca = Path.Combine(dir, VIDEO_PT);
        if (!File.Exists(alvo)) return "vídeo: não encontrado (ignorado)";
        string atual = ShaArq(alvo), pt = ShaArq(novo);
        if (atual == pt) { File.WriteAllText(marca, pt); return "vídeo: já estava traduzido"; }
        bool nosso = File.Exists(marca) && File.Exists(bak) && atual == File.ReadAllText(marca).Trim() && ShaArq(bak) == VIDEO_EN;
        if (atual != VIDEO_EN && !nosso) return "vídeo: diferente do original (ignorado)";
        string tmp = Path.Combine(dir, "prologo.tmp");
        File.Copy(novo, tmp, true);
        if (ShaArq(tmp) != pt) { File.Delete(tmp); throw new Fail(5, "falha ao copiar o vídeo"); }
        if (nosso) File.Delete(alvo);
        else { if (File.Exists(bak)) File.Delete(bak); File.Move(alvo, bak); }
        File.WriteAllText(marca, pt);
        File.Move(tmp, alvo);
        return "vídeo: traduzido";
    }

    static string RestauraVideo(string game)
    {
        string dir = Path.Combine(game, PASTA), alvo = Path.Combine(game, VIDEO), bak = Path.Combine(dir, VIDEO_BAK), marca = Path.Combine(dir, VIDEO_PT);
        if (!File.Exists(bak) || !File.Exists(marca)) return "vídeo: sem backup";
        string r = "vídeo: já não é o nosso (mantido)";
        if (!File.Exists(alvo) || ShaArq(alvo) == File.ReadAllText(marca).Trim())
        {
            if (File.Exists(alvo)) File.Delete(alvo);
            File.Move(bak, alvo);
            r = "vídeo: restaurado";
        }
        else File.Delete(bak);
        File.Delete(marca);
        return r;
    }

    static void Uninstall(string game)
    {
        Console.WriteLine(RestauraVideo(game));
        Console.WriteLine(PatchExe(game, false));
        string vol = Path.Combine(game, "volume.dat");
        string bakPath = Path.Combine(Path.Combine(game, PASTA), BAK);
        if (!File.Exists(bakPath)) throw new Fail(7, "backup não encontrado");
        if (!File.Exists(vol)) { File.Delete(bakPath); return; }
        using (var f = new FileStream(vol, FileMode.Open, FileAccess.ReadWrite, FileShare.None))
            Console.WriteLine(RestoreIfOurs(f, bakPath));
    }

    static int Main(string[] a)
    {
        try
        {
            if (a.Length >= 3 && a[0] == "instalar") { Install(a[1], a[2]); Console.WriteLine(PatchExe(a[1], true)); if (a.Length >= 4) Console.WriteLine(InstalaVideo(a[1], a[3])); }
            else if (a.Length >= 2 && a[0] == "desinstalar") Uninstall(a[1]);
            else if (a.Length >= 3 && a[0] == "verificar")
            {
                FileStream ps; var pay = ReadPayload(a[2], out ps);
                using (ps) using (var f = new FileStream(Path.Combine(a[1], "volume.dat"), FileMode.Open, FileAccess.Read, FileShare.Read)) Verify(f, pay);
                Console.WriteLine("ok");
            }
            else { Console.WriteLine("uso: instalar|desinstalar|verificar <pasta do jogo> [payload.bin]"); return 5; }
            return 0;
        }
        catch (Fail e) { Console.WriteLine("ERRO: " + e.Message); return e.Code; }
        catch (FileNotFoundException e) { Console.WriteLine("ERRO: " + e.Message); return 2; }
        catch (IOException e) { Console.WriteLine("ERRO (arquivo em uso?): " + e.Message); return 4; }
        catch (UnauthorizedAccessException e) { Console.WriteLine("ERRO (permissão): " + e.Message); return 4; }
        catch (Exception e) { Console.WriteLine("ERRO: " + e); return 5; }
    }
}
