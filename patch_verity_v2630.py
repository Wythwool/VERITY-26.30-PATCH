import json
import os
import re
import sys
import uuid
import zipfile

API = "2.9.0-beta"
OUT_FILE = "ThatMob-Verity-PnTMC-v26.30-PATCH-2.9beta.mcaddon"
BP_NAME = "ThatMob's Verity v26.30 PATCH [BP]"
RP_NAME = "ThatMob's Verity v26.30 PATCH [RP]"
PACK_VER = [1, 0, 30]
ENGINE = [1, 21, 90]


def stop(text, code=1):
    print("\nОШИБКА:", text)
    sys.exit(code)


def help_text():
    print("""
Verity patcher для Bedrock v26.30

Обычный запуск:
  py patch_verity_v2630.py "ThatMob's Verity by PnTMC [Add-on] - V26+.mcaddon"

Если оригинальный .mcaddon лежит рядом с патчером и он там один:
  py patch_verity_v2630.py

Если py не работает:
  python patch_verity_v2630.py "ThatMob's Verity by PnTMC [Add-on] - V26+.mcaddon"

Попробовать другой API:
  py patch_verity_v2630.py "файл.mcaddon" --api 2.8.0

Свое имя на выходе:
  py patch_verity_v2630.py "файл.mcaddon" -o fixed.mcaddon
""".strip())


def read_json(z, name):
    try:
        return json.loads(z.read(name).decode("utf-8-sig"))
    except Exception as e:
        stop("не смог прочитать json: " + name + "\n" + str(e))


def write_json(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def folder_name(path):
    return path.split("/", 1)[0]


def where_packs(z):
    bp = None
    rp = None

    for name in z.namelist():
        if not name.endswith("/manifest.json") or name.count("/") != 1:
            continue

        man = read_json(z, name)
        root = folder_name(name)
        types = []

        for mod in man.get("modules", []):
            types.append(mod.get("type"))

        if "resources" in types:
            rp = root
        if "data" in types or "script" in types:
            bp = root

    if not bp or not rp:
        stop("не нашел внутри .mcaddon нормальные BP/RP manifest.json. Скорее всего, это не тот файл.")

    return bp, rp


def new_id():
    return str(uuid.uuid4())


def fix_man(m, side, ids, api):
    m.setdefault("header", {})
    m.setdefault("modules", [])

    m["header"]["version"] = PACK_VER
    m["header"]["min_engine_version"] = ENGINE

    if side == "bp":
        m["header"]["name"] = BP_NAME
        m["header"]["description"] = "ThatMob's Verity - v26.30 patch"
        m["header"]["uuid"] = ids["bp_head"]

        for mod in m["modules"]:
            mod["version"] = PACK_VER
            if mod.get("type") == "data":
                mod["uuid"] = ids["bp_data"]
            elif mod.get("type") == "script":
                mod["uuid"] = ids["bp_script"]

        deps = []
        server_seen = False

        for dep in m.get("dependencies", []):
            if dep.get("module_name") == "@minecraft/server-admin":
                continue

            if dep.get("module_name") == "@minecraft/server":
                deps.append({"module_name": "@minecraft/server", "version": api})
                server_seen = True
                continue

            if "uuid" in dep:
                deps.append({"uuid": ids["rp_head"], "version": PACK_VER})
                continue

            deps.append(dep)

        if not server_seen:
            deps.insert(0, {"module_name": "@minecraft/server", "version": api})

        m["dependencies"] = deps
        return m

    if side == "rp":
        m["header"]["name"] = RP_NAME
        m["header"]["description"] = "ThatMob's Verity resources - v26.30 patch"
        m["header"]["uuid"] = ids["rp_head"]

        for mod in m["modules"]:
            mod["version"] = PACK_VER
            if mod.get("type") == "resources":
                mod["uuid"] = ids["rp_mod"]

        m["dependencies"] = [{"uuid": ids["bp_head"], "version": PACK_VER}]
        return m

    stop("странный тип manifest: " + str(side))


def cut_admin(text):
    text = re.sub(
        r'^\s*import\s*\{\s*transferPlayer\s*\}\s*from\s*["\']@minecraft/server-admin["\'];\s*\n',
        "",
        text,
        flags=re.MULTILINE,
    )

    old = """\t\ttry {\n\t\t\ttransferPlayer(player, { hostname: VOID_HOST, port: VOID_PORT });\n\t\t\treturn;\n\t\t} catch (err) {\n\t\t\tconsole.warn(`verity transferPlayer: ${err}`);\n\t\t}\n\n\t\ttry {\n\t\t\tplayer.kill();\n\t\t} catch {\n\t\t\t/* ignore */\n\t\t}\n\n\t\ttry {\n\t\t\tplayer.runCommand(`kick "${player.name}" Verity only allows the original player.`);\n\t\t} catch (err) {\n\t\t\tconsole.warn(`verity kick: ${err}`);\n\t\t}\n"""

    new = """\t\t// 26.30: server-admin в обычном мире иногда ломает загрузку. оставил kick/kill.\n\t\ttry {\n\t\t\tplayer.runCommand(`kick "${player.name}" Verity only allows the original player.`);\n\t\t\treturn;\n\t\t} catch (err) {\n\t\t\tconsole.warn(`verity kick failed: ${err}`);\n\t\t}\n\n\t\ttry {\n\t\t\tplayer.kill();\n\t\t} catch {\n\t\t\t/* да и ладно */\n\t\t}\n"""

    if old in text:
        text = text.replace(old, new, 1)
    else:
        print("предупреждение: блок transferPlayer не нашёл. import убран, но guardian.js мог уже отличаться.")

    if "transferPlayer(" in text:
        stop("transferPlayer всё ещё остался в guardian.js. Не хочу собирать битый файл.")

    return text


def chat_hacks(api):
    return '''\n\t\tif (lower === "!verityping" || lower === "/verityping" || lower === "!vp") {\n\t\t\tev.cancel = true;\n\t\t\tsystem.run(() => {\n\t\t\t\ttry {\n\t\t\t\t\tsender.sendMessage("§a[Verity patch] скрипты живые. API: %s");\n\t\t\t\t} catch {\n\t\t\t\t\t/* ладно */\n\t\t\t\t}\n\t\t\t});\n\t\t\treturn;\n\t\t}\n\n\t\tif (lower === "!verityspawn" || lower === "/verityspawn" || lower === "!vs") {\n\t\t\tev.cancel = true;\n\t\t\tsystem.run(() => {\n\t\t\t\ttry {\n\t\t\t\t\tconst dir = sender.getViewDirection?.() ?? { x: 0, y: 0, z: 1 };\n\t\t\t\t\tconst pos = {\n\t\t\t\t\t\tx: sender.location.x + dir.x * 2,\n\t\t\t\t\t\ty: sender.location.y + 1.2,\n\t\t\t\t\t\tz: sender.location.z + dir.z * 2,\n\t\t\t\t\t};\n\t\t\t\t\tconst v = sender.dimension.spawnEntity(VERITYBALL_ID, pos);\n\t\t\t\t\tsetVerityTarget(sender);\n\t\t\t\t\tmarkIntroComplete();\n\t\t\t\t\tensureNewGamePhaseOne();\n\t\t\t\t\tapplyPhaseFaces(v);\n\t\t\t\t\tscheduleVerityballGreeting(v);\n\t\t\t\t\tsender.sendMessage("§a[Verity] появился. Напиши: Hey Verity");\n\t\t\t\t} catch (err) {\n\t\t\t\t\ttry {\n\t\t\t\t\t\tsender.sendMessage(`§c[Verity] не смог заспавнить: ${err}`);\n\t\t\t\t\t} catch {\n\t\t\t\t\t\t/* ладно */\n\t\t\t\t\t}\n\t\t\t\t\tconsole.warn(`verity patch spawn: ${err}`);\n\t\t\t\t}\n\t\t\t});\n\t\t\treturn;\n\t\t}\n''' % api


def fix_chat(text, api):
    if "!verityping" not in text:
        spot = "\t\tconst lower = message.trim().toLowerCase();\n"
        if spot not in text:
            stop("не нашёл место, куда вставить команды в scripts/main.js. Похоже, версия аддона уже другая.")
        text = text.replace(spot, spot + chat_hacks(api), 1)

    text = re.sub(r'@minecraft/server\s+2\.8\.0-beta', '@minecraft/server ' + api, text)
    text = re.sub(r'enable Beta APIs \+ @minecraft/server [^"`]+', 'enable Beta APIs + @minecraft/server ' + api, text)
    return text


def zip_name(name, bp_root, rp_root):
    if name == bp_root or name.startswith(bp_root + "/"):
        return BP_NAME + name[len(bp_root):]
    if name == rp_root or name.startswith(rp_root + "/"):
        return RP_NAME + name[len(rp_root):]
    return name


def make_file(src, out, api):
    ids = {
        "bp_head": new_id(),
        "bp_data": new_id(),
        "bp_script": new_id(),
        "rp_head": new_id(),
        "rp_mod": new_id(),
    }

    with zipfile.ZipFile(src, "r") as zin:
        bp_root, rp_root = where_packs(zin)
        print("нашёл BP:", bp_root)
        print("нашёл RP:", rp_root)

        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                old_name = item.filename
                if old_name.endswith("/"):
                    continue

                data = zin.read(old_name)
                new_name = zip_name(old_name, bp_root, rp_root)

                if old_name == bp_root + "/manifest.json":
                    data = write_json(fix_man(read_json(zin, old_name), "bp", ids, api))

                elif old_name == rp_root + "/manifest.json":
                    data = write_json(fix_man(read_json(zin, old_name), "rp", ids, api))

                elif old_name == bp_root + "/scripts/verity_guardian.js":
                    data = cut_admin(data.decode("utf-8")).encode("utf-8")

                elif old_name == bp_root + "/scripts/main.js":
                    data = fix_chat(data.decode("utf-8"), api).encode("utf-8")

                zout.writestr(new_name, data)


def pick_mcaddon():
    files = []
    for name in os.listdir("."):
        low = name.lower()
        if low.endswith(".mcaddon") and "patch" not in low:
            files.append(name)

    if len(files) == 1:
        return files[0]

    if len(files) > 1:
        print("Нашёл несколько .mcaddon рядом:")
        for i, name in enumerate(files, 1):
            print("  " + str(i) + ") " + name)
        try:
            n = int(input("Какой патчить? номер: ").strip())
            return files[n - 1]
        except Exception:
            stop("номер не понял")

    return None


def take_args(argv):
    api = API
    src = None
    out = None

    i = 0
    while i < len(argv):
        a = argv[i]

        if a in ("-h", "--help", "help"):
            help_text()
            sys.exit(0)

        elif a == "--stable":
            api = "2.8.0"

        elif a == "--api":
            i += 1
            if i >= len(argv):
                stop("после --api надо написать версию, например: --api 2.8.0")
            api = argv[i].strip()

        elif a.startswith("--api="):
            api = a.split("=", 1)[1].strip()

        elif a in ("-o", "--out", "--output"):
            i += 1
            if i >= len(argv):
                stop("после -o надо написать имя выходного файла")
            out = argv[i].strip('"')

        elif src is None:
            src = a.strip('"')

        else:
            stop("лишний аргумент: " + a)

        i += 1

    if src is None:
        src = pick_mcaddon()
        if src:
            print("нашёл .mcaddon рядом:", src)

    if src is None:
        help_text()
        stop("укажи путь к оригинальному .mcaddon")

    if out is None:
        if api == API:
            out = OUT_FILE
        else:
            safe = api.replace(".", "_").replace("-", "")
            out = "ThatMob-Verity-PnTMC-v26.30-PATCH-%s.mcaddon" % safe

    return src, out, api


def main():
    src, out, api = take_args(sys.argv[1:])

    src = os.path.abspath(src)
    out = os.path.abspath(out)

    if not os.path.exists(src):
        stop("файл не найден: " + src)
    if not src.lower().endswith(".mcaddon"):
        print("предупреждение: файл не заканчивается на .mcaddon. Я попробую, но это подозрительно.")
    if src == out:
        stop("не патчу поверх оригинала. Укажи другое имя через -o")

    print("патчу файл:", src)
    print("куда сохраняю:", out)
    print("api:", api)
    make_file(src, out, api)

    print("\nготово:")
    print(out)
    print("\nОткрой этот .mcaddon двойным кликом и включи в мире RP + BP + Бета-версии API.")
    print("Проверка в игре: !verityping")


if __name__ == "__main__":
    main()







