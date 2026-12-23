#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Fivem.cpp yamasi v4 - satir tabanli; '{' ararken bos satir ve yorum atlar.
import sys, re, shutil

BUILD_FOUND_NEW = """\t\tif (Build_Found)
\t\t{
\t\t\t// Attach ONCE: ScanForOffsets ve JSON dogrulamasi ancak handle
\t\t\t// varken okuyabilir.
\t\t\tM_base::mem::AttachProces(Pid);

\t\t\tScanForOffsets();
\t\t\tLoadOverridesFromJson();   // son soz dosyanin
\t\t\tProbeGlobals();            // log: hangi global gecerli

\t\t\tInitializeServerInfo();
\t\t}"""

BUILD_3889 = """\t\telse if (buildNumber == 3889)
\t\t{
\t\t\tPid = GetGTAPID();
\t\t\tif (Pid)
\t\t\t{
\t\t\t\tGameBuild = GAME_VERSION_GTA_b3889;
\t\t\t\tModuleName = GetProcessName(Pid);
\t\t\t}

\t\t\tModuleBase = M_base::mem::GetModuleBaseByName(Pid, M_base::Misc::String2WString(ModuleName));
\t\t\tif (ModuleBase)
\t\t\t{
\t\t\t\tApplyBuild3407();          // dokumde olmayan alanlar icin temel

\t\t\t\tWorld           = ModuleBase + 0x2503A58;
\t\t\t\tReplayInterface = ModuleBase + 0x1F6A678;  // UNVERIFIED
\t\t\t\tViewPort        = ModuleBase + 0x1F6B320;
\t\t\t\tCamera          = ModuleBase + 0x1F6BF08;
\t\t\t\tHandleBullet    = ModuleBase + 0x103231A;
\t\t\t\tBlipList = PlayerAimingAt = bIsPlayerAiming = 0;

\t\t\t\tHealth        = 0x27C;
\t\t\t\tMaxHealth     = 0x280;
\t\t\t\tArmor         = 0x1508;
\t\t\t\tPlayerInfo    = 0x10A8;
\t\t\t\tPlayerNetID   = 0xE8;
\t\t\t\tWeaponManager = 0x10B8;
\t\t\t\tFragInsNmGTA  = 0x1430;
\t\t\t\tLastVehicle   = 0xDD0;
\t\t\t\tPedInterface  = 0x18;
\t\t\t\tPedList       = 0xC8;
\t\t\t\tActiveCam     = 0x2C0;
\t\t\t\tViewMatrix    = 0x4EC;

\t\t\t\tBuild_Found = true;
\t\t\t}
\t\t}

"""

JSON_FUNCS = r"""	std::string CFiveFramework::JsonPath()
	{
		char exe[MAX_PATH] = {};
		GetModuleFileNameA(nullptr, exe, MAX_PATH);
		std::string p(exe);
		const size_t s = p.find_last_of("\\/");
		return (s == std::string::npos ? std::string() : p.substr(0, s + 1)) + "build_offsets.json";
	}

	static uintptr_t JsonRva(const std::string& all, const char* key, bool* verified)
	{
		const std::string k = std::string("\"") + key + "\"";
		size_t p = all.find(k);
		if (p == std::string::npos) return 0;

		p = all.find(':', p + k.size());
		if (p == std::string::npos) return 0;

		const size_t rva = all.find("\"rva\"", p);
		const size_t quote = all.find('"', p + 1);
		if (rva != std::string::npos && (quote == std::string::npos || rva < quote))
		{
			p = all.find(':', rva);
			if (p == std::string::npos) return 0;
		}

		const size_t v = all.find('"', p + 1);
		if (v == std::string::npos) return 0;
		const size_t e = all.find('"', v + 1);
		if (e == std::string::npos) return 0;

		if (verified)
		{
			*verified = true;
			const size_t close = all.find('}', e);
			const size_t vf = all.find("\"verified\"", p);
			if (vf != std::string::npos && (close == std::string::npos || vf < close))
			{
				const size_t f = all.find("false", vf);
				if (f != std::string::npos && (close == std::string::npos || f < close)) *verified = false;
			}
		}

		return (uintptr_t)_strtoui64(all.substr(v + 1, e - v - 1).c_str(), nullptr, 0);
	}

	void CFiveFramework::LoadOverridesFromJson()
	{
		const std::string path = JsonPath();
		std::ifstream f(path);
		if (!f.is_open()) { CheatLog(("build_offsets.json acilmadi: " + path).c_str()); return; }

		std::string all((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
		f.close();
		if (all.size() < 10) return;

		struct G { const char* n; uint64_t* t; };
		G globals[] = {
			{ "World", &World }, { "ReplayInterface", &ReplayInterface },
			{ "ViewPort", &ViewPort }, { "Camera", &Camera },
			{ "HandleBullet", &HandleBullet }, { "BlipList", &BlipList },
			{ "PlayerAimingAt", &PlayerAimingAt }, { "bIsPlayerAiming", &bIsPlayerAiming },
		};
		for (auto& g : globals)
		{
			bool ver = true;
			const uintptr_t v = JsonRva(all, g.n, &ver);
			if (!v) continue;
			*g.t = ModuleBase + v;
			char b[192];
			snprintf(b, sizeof(b), "json: %s = 0x%llX%s", g.n, (unsigned long long)v, ver ? "" : "  [UNVERIFIED]");
			CheatLog(b);
		}

		struct S { const char* n; uint64_t* t; };
		S structs[] = {
			{ "PedList", &PedList }, { "PedInterfaceChild", &PedInterface },
			{ "ActiveCam", &ActiveCam }, { "Health", &Health }, { "MaxHealth", &MaxHealth },
			{ "Armor", &Armor }, { "PlayerInfo", &PlayerInfo }, { "NetId", &PlayerNetID },
			{ "WeaponManager", &WeaponManager }, { "Vehicle", &LastVehicle },
			{ "ViewMatrix", &ViewMatrix },
		};
		for (auto& s : structs)
		{
			bool ver = true;
			const uintptr_t v = JsonRva(all, s.n, &ver);
			if (v) *s.t = v;
		}

		CheatLog("json: uygulandi");
	}

	void CFiveFramework::ProbeGlobals()
	{
		auto heap = [](uint64_t v) { return v > 0x10000 && v < 0x0000700000000000ULL; };

		struct P { const char* n; uint64_t g; bool isCode; };
		P list[] = {
			{ "World", World, false }, { "ReplayInterface", ReplayInterface, false },
			{ "ViewPort", ViewPort, false }, { "Camera", Camera, false },
			{ "HandleBullet", HandleBullet, true },
		};

		for (auto& p : list)
		{
			uint64_t v = 0;
			bool ok = false;
			if (p.g)
			{
				if (p.isCode) ok = p.g >= ModuleBase && p.g < ModuleBase + 0x61D8000ULL;
				else { v = M_base::mem::Read<uint64_t>(p.g); ok = heap(v); }
			}
			char b[192];
			snprintf(b, sizeof(b), "probe %-16s global=0x%llX -> 0x%llX  %s",
				p.n, (unsigned long long)p.g, (unsigned long long)v, ok ? "OK" : "BAD");
			CheatLog(b);
		}
	}
"""


def brace_end(text, start):
    depth = 0
    i = start
    while i < len(text):
        c = text[i]
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise RuntimeError("eslesen '}' bulunamadi")


def off(lines, idx, col):
    return sum(len(l) + 1 for l in lines[:idx]) + col


def block_span(text, head_regex, label):
    """head_regex ile eslesen satiri bulur, sonra '{' arar. Arada bos
    satir ve // yorumlari atlanir. (bas, son) dondurur."""
    lines = text.split("\n")
    pat = re.compile(r"^[ \t]*" + head_regex)
    hits = [i for i, l in enumerate(lines) if pat.match(l)]
    if len(hits) != 1:
        raise RuntimeError("%s: %d eslesme (1 olmali)" % (label, len(hits)))

    i = hits[0]
    col = lines[i].find("{")
    if col == -1:
        j = i + 1
        while j < len(lines) and (lines[j].strip() == "" or lines[j].strip().startswith("//")):
            j += 1
        if j >= len(lines) or "{" not in lines[j]:
            raise RuntimeError("%s: '{' bulunamadi" % label)
        print("  eslesen baslik %d: %r" % (i + 1, lines[i]))
        print("  acilis blogu %d: %r" % (j + 1, lines[j]))
        ob = off(lines, j, lines[j].index("{"))
    else:
        print("  eslesen baslik %d: %r" % (i + 1, lines[i]))
        ob = off(lines, i, col)

    indent = len(lines[i]) - len(lines[i].lstrip())
    return off(lines, i, indent), brace_end(text, ob)


def dump(text):
    print("\n--- TESHIS ---")
    for i, line in enumerate(text.split("\n"), 1):
        if ("Build_Found" in line or "ScanForOffsets" in line
                or "LoadOverridesFromJson" in line or "ProbeGlobals" in line):
            print("%5d | %s" % (i, repr(line)))
    print("--- son ---")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print("kullanim: python patch_fivem.py Fivem.cpp")
        return 1

    path = args[0]
    raw = open(path, "r", encoding="utf-8", errors="surrogateescape", newline="").read()
    crlf = "\r\n" in raw
    text = raw.replace("\r\n", "\n")

    for probe in ("ApplyBuild3407", "ScanForOffsets", "UpdateEntityList"):
        if probe not in text:
            print("HATA: bu dosyada '%s' yok. Yanlis Fivem.cpp." % probe)
            return 3

    try:
        print("[1/5] Build_Found blogu")
        s, e = block_span(text, r"if\s*\(\s*Build_Found\s*\)", "Build_Found blogu")
        text = text[:s] + BUILD_FOUND_NEW + text[e + 1:]

        print("[2/5] 3889 dali")
        s2, _ = block_span(text, r"if\s*\(\s*!\s*Build_Found\s*\)", "!Build_Found blogu")
        text = text[:s2] + BUILD_3889 + text[s2:]

        print("[3/5] LoadOverridesFromJson")
        s3, e3 = block_span(text, r"void\s+CFiveFramework\s*::\s*LoadOverridesFromJson\s*\(\s*\)",
                            "LoadOverridesFromJson")
        text = text[:s3] + JSON_FUNCS.rstrip("\n") + text[e3 + 1:]

        print("[4/5] ApplyBuild3407 yapi offsetleri")
        pat4 = re.compile(r"(?m)^[ \t]*BlipList[ \t]*=[^\n]*0x20440C8[^\n]*;")
        m4 = list(pat4.finditer(text))
        if len(m4) != 1:
            raise RuntimeError("ApplyBuild3407 BlipList satiri: %d eslesme" % len(m4))
        ins = ("\n\n\t\tPedInterface = 0x18;\n\t\tPedList      = 0x100;\n"
               "\t\tActiveCam    = 0x2C0;\n\t\tHealth       = 0x280;\n\t\tViewMatrix   = 0x4EC;")
        text = text[:m4[0].end()] + ins + text[m4[0].end():]

        print("[5/5] IsValidReplayGlobal -> PedList")
        pat5 = re.compile(r"pedInterface\s*\+\s*0x100")
        m5 = list(pat5.finditer(text))
        if len(m5) != 1:
            raise RuntimeError("IsValidReplayGlobal PedList: %d eslesme" % len(m5))
        text = text[:m5[0].start()] + "pedInterface + PedList" + text[m5[0].end():]

    except RuntimeError as ex:
        print("\nHATA: %s" % ex)
        dump(text)
        return 2

    if crlf:
        text = text.replace("\n", "\r\n")
    shutil.copyfile(path, path + ".bak")
    open(path, "w", encoding="utf-8", errors="surrogateescape", newline="").write(text)

    print("\nTAMAM. Yedek: %s.bak" % path)
    print("Derlemeden once 'GAME_VERSION_GTA_b3889' ve ProbeGlobals/JsonPath/ViewMatrix")
    print("bildirimlerinin Fivem.hpp'de oldugunu kontrol et.")
    return 0


if __name__ == "__main__":
    sys.exit(main())