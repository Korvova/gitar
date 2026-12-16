# -*- coding: utf-8 -*-
# ВСЯ ВИКИ ОДНИМ ФАЙЛОМ — чтобы отдать другому ИИ, который не умеет ходить по ссылкам. Собирает wiki/dlya_ii/vsya_viki.md: входная страница, задание по механике,
# свежая часть журнала 3D-модели, потом все страницы вики — сначала нынешние, в конце история. Ссылки на старую вики Яндекса заменяет на страницы в репозитории.
# Запуск из корня репозитория: python tools/viki_odnim_fajlom.py      (после больших правок вики — запустить заново)
import io, os, re, sys
K = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); W = os.path.join(K, "wiki"); RAW = "https://raw.githubusercontent.com/Korvova/gitar/main/"
def chit(*p): return io.open(os.path.join(K, *p), encoding="utf-8").read()
SEJCHAS = ["hronika", "t-korpus", "t-struny"]
PRIGODITSYA = ["t-tros-reabilitacija", "t-taktilka", "t-telezhki", "t-soft", "t-elektronika", "t-plan", "t-marketing", "t-plata-4-motora", "t-plata", "arxitektura", "pechat-sborka", "proshivka-esp32"]
ISTORIYA = ["t-grif", "t-grif-pod-telezhki", "t-grif-v-deke", "t-grif-v-deke-ot-astra", "t-variant-s-telezhkami", "t-polozhenie-telezhek", "t-sborka-korotkij-grif", "t-sborka-grif", "t-instrukcija-sborki", "t-instrukcija-grif",
            "t-magnitnaja-versija", "t-magnitnaja-versija-2", "t-magnitnyj-krivoshyp", "t-instrukcija-magnit", "t-motorchik-v-telezhki", "t-instrukcija-nit", "t-sborka-lazernaja-rezka", "t-peremeshchenie-po-grifu", "index", "t-3d-modeli"]
est = {f[:-3] for f in os.listdir(W) if f.endswith(".md")}; net = est - set(SEJCHAS + PRIGODITSYA + ISTORIYA); lish = set(SEJCHAS + PRIGODITSYA + ISTORIYA) - est
assert not net and not lish, ("страницы не разложены по разделам: %s; нет файлов: %s" % (sorted(net), sorted(lish)))
def chisto(t):
    t = t.replace("\r", ""); t = re.sub(r"!\[[^\]]*\]\(/homepage[^)]*\)", "(картинка осталась в старой вики)", t); t = re.sub(r":file\[([^\]]*)\]\([^)]*\)(\{[^}]*\})?", r"(файл \1 остался в старой вики)", t)
    def ssyl(m): n = m.group(1).split("/")[0]; return "](" + RAW + "wiki/%s.md)" % n if n in est else "] (этой страницы в репозитории нет)"
    t = re.sub(r"\]\((?:https://wiki\.yandex\.ru)?/homepage/iniciativa\.-razrabotka/jepik-ruka-gitara/([^)#\s]+)[^)]*\)", ssyl, t); t = re.sub(r"(!\[[^\]]*\]\([^)\s]+)\s+=\d*x\d*\)", r"\1)", t)
    t = re.sub(r"\n&nbsp;(?=\n)", "", t); return re.sub(r"\n{3,}", "\n\n", t).strip()
def otnos(t, baza): return re.sub(r"\]\((?!https?:|#)([^)\s]+)\)", lambda m: "](" + RAW + os.path.normpath(os.path.join(baza, m.group(1))).replace("\\", "/") + ")", t)
def list_(zag, put, t): return "\n\n\n" + "=" * 100 + "\n# СТРАНИЦА: %s\n(файл в репозитории: %s)\n" % (zag, put) + "=" * 100 + "\n\n" + t
def zagolovok(n):
    m = re.search(r"\[(?:💤 )?([^\]]+)\]\([^)]*/%s\)" % re.escape(n), chit("wiki", "index.md")); return (m.group(1) if m else {"index": "Старое оглавление вики", "t-marketing": "Маркетинг, заметки", "t-instrukcija-nit": "Инструкция: как завести нить", "t-3d-modeli": "Старые вложения с 3D-моделями"}.get(n, n))
out = ["# Рука гитары: вся вики проекта одним файлом\n\nСобрано скриптом `tools/viki_odnim_fajlom.py`. Начало — то, что верно сейчас; дальше страницы, которые местами устарели; в конце история отложенных вариантов.\nКаждая страница начинается со строки «# СТРАНИЦА: …».\n"]
out.append(list_("ЧИТАТЬ ПЕРВОЙ — что за проект и где мы сейчас", "wiki/dlya_ii/README.md", chit("wiki", "dlya_ii", "README.md")))
out.append(list_("Задание по узлу с тележками (нынешняя механика)", "3-0/dizajn/zadanie_dlya_ii/README.md", otnos(chit("3-0", "dizajn", "zadanie_dlya_ii", "README.md"), "3-0/dizajn/zadanie_dlya_ii")))
n = chit("3-0", "dizajn", "nakladki", "README.md"); a, b = n.index("## Где мы сейчас"), n.index("\n## ", n.index("## Где мы сейчас") + 5); z = n.index("## Заход 26"); kz = n.index("## Заход 19 ")
out.append(list_("Журнал 3D-модели, свежая часть: сводка и заходы 26–20 (остальное — в файле)", "3-0/dizajn/nakladki/README.md", otnos(n[a:b].strip() + "\n\n" + n[z:kz].strip(), "3-0/dizajn/nakladki")))
for razd, sp in (("ВЕРНО СЕЙЧАС", SEJCHAS), ("ПРИГОДИТСЯ, МЕСТАМИ УСТАРЕЛО", PRIGODITSYA), ("ИСТОРИЯ: ОТЛОЖЕНО ИЛИ ОТВЕРГНУТО", ISTORIYA)):
    for q in sp: out.append(list_("%s — %s" % (zagolovok(q), razd), "wiki/%s.md" % q, chisto(chit("wiki", q + ".md"))))
t = "".join(out) + "\n"; p = os.path.join(W, "dlya_ii", "vsya_viki.md"); io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("wiki/dlya_ii/vsya_viki.md: страниц %d, знаков %d, %.2f МБ; ссылок на старую вики осталось %d" % (len(out) - 1, len(t), len(t.encode("utf-8")) / 1e6, len(re.findall(r"\]\([^)]*homepage/", t))))
