#!/usr/bin/env python3
"""Baut die Rechtstext-Seiten aus den Vorlagen unten und daten.json.

Sprachen: de und en vollständig (Datenschutz, Impressum, Support, Nutzungsbedingungen, Kaffee),
es und fr nur die beiden Seiten, die App Store Connect je Sprache verlangt (Datenschutz, Support).
Stand der Inhalte: geprüft gegen die App vor 1.0, 07.12.2026.

Aufruf:  python3 bauen.py            -> schreibt index.html, de/, en/, es/, fr/ (neben dieses Skript)
         python3 bauen.py --pruefen  -> zählt nur offene Platzhalter, schreibt nichts (Rückgabewert 1, wenn welche offen sind)

Leere Angaben in daten.json erscheinen als gelbe Markierung [NAME]. Nichts wird veröffentlicht.
"""
import json, re, sys, html
from pathlib import Path

HIER = Path(__file__).resolve().parent
D = json.loads((HIER / "daten.json").read_text(encoding="utf-8"))
OFFEN = set()
OPTIONAL = {"USTID", "TELEFON"}

APP = "Partie – Spielesammlung"


def val(k):
    v = (D.get(k) or "").strip()
    if v:
        return html.escape(v)
    OFFEN.add(k)
    return f'<mark class="platzhalter">[{k}]</mark>'


def fill(t):
    # In Attributen (mailto:) darf kein HTML-Element stehen: dort nur Klartext-Platzhalter.
    def attr(m):
        k = m.group(1)
        v = (D.get(k) or "").strip()
        if not v:
            OFFEN.add(k)
            return f"mailto:[{k}]"
        return "mailto:" + html.escape(v)
    t = re.sub(r"mailto:\{\{([A-Z_]+)\}\}", attr, t)
    t = re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: val(m.group(1)), t)
    return t


# ---------------------------------------------------------------- Seitenrahmen
# Jede Seite hat einen Schlüssel (privacy, legal, support, terms, coffee) und je Sprache einen Dateinamen.
SEITEN = {
    "de": {"privacy": ("datenschutz", "Datenschutz"), "legal": ("impressum", "Impressum"), "support": ("support", "Support"),
           "terms": ("nutzungsbedingungen", "Nutzungsbedingungen"), "coffee": ("kaffee", "Kaffee-Hinweise")},
    "en": {"privacy": ("privacy", "Privacy"), "legal": ("legal-notice", "Legal notice"), "support": ("support", "Support"),
           "terms": ("terms", "Terms of use"), "coffee": ("coffee", "Coffee tip")},
    "es": {"privacy": ("privacidad", "Privacidad"), "support": ("soporte", "Soporte")},
    "fr": {"privacy": ("confidentialite", "Confidentialité"), "support": ("assistance", "Assistance")},
}
SPRACHNAME = {"de": "Deutsch", "en": "English", "es": "Español", "fr": "Français"}
STAND_WORT = {"de": "Stand", "en": "Last updated", "es": "Última actualización", "fr": "Dernière mise à jour"}
VON_WORT = {"de": "Eine App von", "en": "An app by", "es": "Una app de", "fr": "Une app de"}
# Seiten, die es in es/fr nicht gibt, verweisen auf die englische Fassung.
ERSATZ = "en"


def schluessel(lang, slug):
    for k, (s, _) in SEITEN[lang].items():
        if s == slug:
            return k
    raise KeyError((lang, slug))


def seite(lang, slug, titel, body):
    k = schluessel(lang, slug)
    nav = " ".join(f'<a href="{s}.html">{t}</a>' for s, t in SEITEN[lang].values())
    if lang in ("es", "fr"):
        s, name = SEITEN[ERSATZ]["legal"]
        nav += f' <a href="../{ERSATZ}/{s}.html" hreflang="{ERSATZ}">{name} (EN)</a>'
    sprachen = " ".join(
        f'<a href="../{l}/{SEITEN[l].get(k, SEITEN[ERSATZ][k])[0] if k in SEITEN[l] else SEITEN[ERSATZ][k][0]}.html" hreflang="{l}">{SPRACHNAME[l]}</a>'
        for l in SEITEN if l != lang and k in SEITEN[l])
    stand = D.get("STAND_" + lang.upper(), D.get("STAND", "")) if lang != "de" else D.get("STAND", "")
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{titel} – {APP}</title>
<link rel="stylesheet" href="../style.css">
</head>
<body>
<header><a class="marke" href="../index.html">{APP}</a>
<nav>{nav} {sprachen}</nav></header>
<main>
{fill(body)}
<p class="stand">{STAND_WORT[lang]}: {stand}</p>
</main>
<footer>{APP} · {VON_WORT[lang]} {val("NAME")}</footer>
</body>
</html>
"""


ANSCHRIFT = "{{NAME}}<br>{{STRASSE}}<br>{{PLZ_ORT}}"

# ---------------------------------------------------------------- DEUTSCH
DE = {}

DE["datenschutz"] = ("Datenschutzerklärung", f"""
<h1>Datenschutzerklärung</h1>
<div class="kurz"><strong>Kurz gesagt:</strong> Die App „{APP}“ sammelt keine Daten über dich. Es gibt kein Konto, keine Werbung, kein Tracking und keine Auswertung. Was du in der App tust, bleibt auf deinem Gerät, in deiner eigenen iCloud (wenn sie auf deinem Gerät für Partie an ist) oder bei Apple (Game Center, App Store). Der Anbieter sieht davon nichts.</div>

<h2>1. Verantwortlicher</h2>
<p>Verantwortlich im Sinne der Datenschutz-Grundverordnung (DSGVO) ist:</p>
<p>{ANSCHRIFT}<br>E-Mail: <a href="mailto:{{{{MAIL}}}}">{{{{MAIL}}}}</a></p>
<p>Einen Datenschutzbeauftragten gibt es nicht; die gesetzliche Pflicht dazu besteht nicht.</p>

<h2>2. Was die App nicht tut</h2>
<ul>
<li>Sie legt kein Konto an und verlangt keine Anmeldung.</li>
<li>Sie zeigt keine Werbung und nutzt keine Werbe-Kennung.</li>
<li>Sie verfolgt dich nicht (kein Tracking, auch nicht über andere Apps oder Webseiten).</li>
<li>Sie enthält keine Analyse-, Absturzberichts- oder sonstigen Fremdbibliotheken.</li>
<li>Sie spricht keinen eigenen Server des Anbieters an. Es gibt keinen.</li>
</ul>

<h2>3. Daten auf deinem Gerät</h2>
<p>Spielstände, Statistik, Erfolge, Einstellungen sowie die Spieler, die du anlegst (Name, auf Wunsch ein Profilfoto aus deiner Fotomediathek), speichert die App auf deinem Gerät und, wenn iCloud an ist, in deiner eigenen iCloud (siehe unten). Das Profilfoto wählst du selbst über die Foto-Auswahl des Systems; die App erhält nur das gewählte Bild, keinen Zugriff auf deine Mediathek. Unter „Daten“ in den Einstellungen der App siehst du alles und kannst es löschen. Löschst du die App, sind diese Daten vom Gerät entfernt (eine Kopie in deiner iCloud bleibt, siehe unten).</p>
<p>Gibst du Namen von Mitspielerinnen und Mitspielern ein, verarbeitest du diese rein privat auf deinem Gerät.</p>

<h2>4. Die Funktionen im Einzelnen</h2>
<table>
<tr><th>Funktion</th><th>Was passiert</th></tr>
<tr><td>iCloud-Abgleich</td><td>Ist iCloud auf deinem Gerät für Partie an, legt die App von selbst einen Abgleich in <em>deiner privaten iCloud-Datenbank</em> (CloudKit) ab, damit deine eigenen Geräte denselben Stand haben. Die Daten liegen in deinem iCloud-Konto bei Apple. Der Anbieter hat keinen Zugriff darauf. Ausschalten kannst du das jederzeit in den iOS-Einstellungen unter deinem Namen → iCloud.</td></tr>
<tr><td>Game Center</td><td>Bist du bei Game Center angemeldet, meldet die App Bestwerte und Erfolge an Apple. Anzeigename und Sichtbarkeit bestimmst du in Game Center. Verarbeitet werden sie von Apple nach den Datenschutzregeln von Apple; der Anbieter erhält keine Daten.</td></tr>
<tr><td>Online mit Freunden</td><td>Lädst du über Game Center jemanden zu einer Partie ein oder nimmst eine Einladung an, vermittelt Apple die Verbindung. Dein Anzeigename aus Game Center und die Spielzüge gehen an die Personen, mit denen du spielst. Einen eigenen Server des Anbieters gibt es dafür nicht; der Anbieter erhält nichts. Ohne Einladung findet keine Verbindung statt.</td></tr>
<tr><td>Freunde herausfordern</td><td>Forderst du über Game Center jemanden heraus, dieselbe Partie zu spielen, legt Apple dafür eine Partie über Tage an. Darin stehen nur die Aufgabe (welches Spiel, Stufe und Startwert), dein Anzeigename aus Game Center und dein Ergebnis (zum Beispiel geschafft, Punkte oder Zeit). Die eingeladenen Personen sehen das und tragen ihr eigenes Ergebnis ein. Ein Einladungs-Link enthält dein Spiel, deinen Anzeigenamen und eine Zufallszahl, keine Kennung von dir. Apple vermittelt das nach seinen Datenschutzregeln; einen eigenen Server des Anbieters gibt es nicht, der Anbieter erhält nichts. Im Kinder-Modus gibt es keine Herausforderungen.</td></tr>
<tr><td>Kamera (Würfel lesen, Code am Tisch)</td><td>Die Kamera wird nur benutzt, wenn du echte Würfel lesen lässt oder den Code einer Tischrunde scannst, um beizutreten. Das Bild wird auf deinem Gerät ausgewertet, nicht gespeichert und nicht verschickt. Zugriff erlaubst oder entziehst du in den iOS-Einstellungen.</td></tr>
<tr><td>Zweites Gerät, Tischrunde (lokales Netz)</td><td>Zum Lesen der Würfel mit einem zweiten Gerät und zum gemeinsamen Spielen verbinden sich Geräte direkt miteinander (Multipeer, Bonjour im lokalen Netz oder Bluetooth/WLAN-Direktverbindung). Übertragen werden nur Spieldaten (z. B. die gelesenen Augenzahlen, Spielzüge), verschlüsselt und nur zwischen den beteiligten Geräten, nicht über das Internet. Die Kopplung erfolgt mit einem Code, den du eingibst. Der Zugriff auf das lokale Netz ist eine Systemabfrage, die du verweigern kannst.</td></tr>
<tr><td>KI-Funktionen (Suche, Regel-Chat)</td><td>Wenn dein Gerät sie unterstützt, nutzt die App das Sprachmodell des Systems (Apple Intelligence) <em>direkt auf dem Gerät</em>. Deine Eingaben verlassen das Gerät dafür nicht und gehen nicht an den Anbieter. Ohne dieses Modell arbeitet die Suche mit einfachen Stichworten.</td></tr>
<tr><td>Gesichtserkennung (Kinder-Modus)</td><td>Zum Ausschalten des Kinder-Modus kann das System Face ID, Touch ID oder den Gerätecode abfragen. Die App erfährt nur „bestanden“ oder „nicht bestanden“, nie biometrische Daten.</td></tr>
<tr><td>Hinweis auf eine neue Fassung</td><td>Damit du von einer neuen Fassung der App erfährst, fragt die App beim Öffnen höchstens alle zwölf Stunden bei Apples öffentlicher App-Store-Abfrage (itunes.apple.com) nach, welche Fassung dort steht und seit wann. Gesendet werden nur die Kennung der App und die Region deines Geräts (zum Beispiel „DE“), keine Angaben über dich oder dein Spielen, ohne Cookies und ohne Anmeldung. Wie bei jeder Internetverbindung sieht Apple dabei technisch deine IP-Adresse. Die Antwort bleibt auf deinem Gerät; der Anbieter erhält nichts. Steht eine neuere Fassung seit mindestens drei Tagen im App Store, zeigt die App dazu einmal einen kurzen Hinweis. Im Kinder-Modus und vor dem Ende der Einführung fragt die App nicht.</td></tr>
<tr><td>Neue Inhalte laden</td><td>Die App fragt gelegentlich (höchstens etwa alle zwölf Stunden) bei Apples iCloud-Dienst nach neuen Rätseln und Wortlisten (öffentlicher Bereich von CloudKit, kein Server des Anbieters). Dabei werden keine Angaben über dich, dein Gerät oder dein Spielen gesendet, und es ist keine Anmeldung nötig. Wie bei jeder Internetverbindung sieht Apple dabei technisch deine IP-Adresse. Auf demselben Weg kann der Anbieter eine Funktion, die einen Fehler hat, vorübergehend ausschalten. Du kannst das in der App unter Einstellungen → Daten → „Neue Inhalte laden“ ausschalten.</td></tr>
<tr><td>Sicherung als Datei</td><td>Die App schreibt einmal am Tag eine Sicherung deiner Daten als Datei, wenn sich etwas geändert hat: in dein iCloud Drive (Ordner „Partie“) oder, ohne iCloud Drive, in den Ordner der App in „Dateien“. Du kannst diese Dateien dort sehen, kopieren und löschen. Der Anbieter hat keinen Zugriff darauf. Du kannst das in der App unter Einstellungen → Daten → Sicherung („Automatisch sichern“) ausschalten.</td></tr>
<tr><td>Vorlesen</td><td>Liest die App Regeln oder Ansagen vor, nutzt sie die Sprachausgabe des Systems auf deinem Gerät. Es wird nichts aufgenommen und nichts übertragen.</td></tr>
<tr><td>Mitteilungen</td><td>Erinnerungen plant die App lokal auf deinem Gerät. Außerdem kann ich selten kurze Neuigkeiten schicken, zum Beispiel zu einer neuen Fassung. Das ist von sich aus aus. Nur wenn du in der App unter Einstellungen → Mitteilungen „Neuigkeiten von Partie“ einschaltest, legt die App im öffentlichen Bereich von Apples iCloud-Dienst (CloudKit) ein Abonnement an, und Apple stellt die Nachricht über seinen Mitteilungsdienst zu. Apple verknüpft das Abonnement mit einer zufälligen, nur für diese App gültigen Kennung deines iCloud-Kontos; deinen Namen oder deine Mail-Adresse erfahre ich dabei nicht. Die Neuigkeiten erscheinen auch in der App unter „Mitteilungen“. Einen eigenen Server des Anbieters gibt es dafür nicht. Im Kinder-Modus gibt es keine Neuigkeiten. Du kannst die Neuigkeiten dort jederzeit wieder ausschalten, alle Mitteilungen auch in den iOS-Einstellungen.</td></tr>
<tr><td>Widget, Live-Aktivität, Suche, Kurzbefehle</td><td>Diese zeigen oder öffnen Inhalte der App und nutzen dafür nur Daten auf deinem Gerät (gemeinsamer App-Speicher von App und Widget). Es wird nichts an den Anbieter übertragen.</td></tr>
<tr><td>In Fotos sichern</td><td>Sicherst du ein Ergebnis als Bild oder Video in deiner Fotomediathek, fragt das System vorher nach deiner Erlaubnis. Die App darf dann nur etwas hinzufügen und sieht deine vorhandenen Fotos nicht. Es wird nichts an den Anbieter übertragen.</td></tr>
<tr><td>Teilen und Herausforderungs-Links</td><td>Wenn du ein Ergebnis oder eine Herausforderung teilst, entscheidest du selbst, wohin (Nachrichten, Mail …). Ein Link kann dabei Angaben enthalten, die du eingegeben hast (z. B. dein Anzeigename und dein Ergebnis). Sie gehen an die Empfängerin oder den Empfänger, den du wählst; der Anbieter erhält sie nicht. Geteilte Links können auf diese Webseite führen. Öffnet sich ein solcher Link im Browser statt in der App, erhält der Hoster GitHub die Adresse des Links samt diesen Angaben.</td></tr>
<tr><td>Links zu Webseiten</td><td>Die App enthält Links, etwa zu Quellen zur Herkunft der Spiele (z. B. Wikipedia). Tippst du einen an, öffnet er sich im Browser; ab da gelten die Datenschutzregeln der jeweiligen Seite.</td></tr>
<tr><td>„Spendier mir einen Kaffee“</td><td>Falls die App diese freiwillige Möglichkeit anbietet, wickelt Apple die Zahlung ab (In-App-Kauf). Der Anbieter erfährt weder Namen noch Zahlungsdaten, sondern höchstens in Apples Berichten anonymisierte Verkaufszahlen. Mehr unter „Kaffee-Hinweise“.</td></tr>
</table>

<h2>5. Apple als eigener Verantwortlicher</h2>
<p>Für App Store, TestFlight, iCloud, Game Center und die Zahlungsabwicklung ist Apple selbst verantwortlich. Dafür gilt die Datenschutzrichtlinie von Apple: <a href="https://www.apple.com/legal/privacy/">apple.com/legal/privacy</a>. Apple stellt dem Anbieter Verkaufs- und Nutzungsberichte in zusammengefasster, nicht personenbezogener Form bereit, wenn du in den iOS-Einstellungen dem Teilen von Analysedaten mit Entwicklern zugestimmt hast.</p>

<h2>6. Diese Webseite</h2>
<p>Diese Seiten (Datenschutz, Impressum, Support …) liegen bei GitHub Pages (GitHub Inc., eine Tochter von Microsoft, USA). Beim Aufruf verarbeitet der Hoster technisch notwendige Verbindungsdaten, insbesondere deine IP-Adresse, Datum und Uhrzeit, aufgerufene Seite und Browser-Angaben, in Server-Protokollen. Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO (Interesse an einer sicheren, stabilen Bereitstellung der Seiten). Eine Übermittlung in die USA kann dabei stattfinden; GitHub verweist dafür auf das EU-US Data Privacy Framework bzw. Standardvertragsklauseln. Näheres: <a href="https://docs.github.com/de/site-policy/privacy-policies/github-general-privacy-statement">Datenschutzerklärung von GitHub</a>.</p>
<p>Diese Seiten setzen keine Cookies, binden keine Skripte, Schriften oder Karten von Dritten ein und nutzen keine Analyse.</p>

<h2>7. Kontakt per E-Mail</h2>
<p>Wenn du mir schreibst, verarbeite ich deine Mail-Adresse und den Inhalt deiner Nachricht, um zu antworten (Art. 6 Abs. 1 lit. b oder f DSGVO). Ich lösche die Nachricht, sobald die Sache erledigt ist und keine Aufbewahrungspflicht besteht. Bitte schicke keine Spielstände oder sensible Angaben, die für dein Anliegen nicht nötig sind.</p>
<p>Die Zeile „Rückmeldung schreiben“ in der App öffnet dein Mail-Programm mit einer vorbereiteten Nachricht. Sie enthält die Fassung der App, die iOS-Version, das Gerätemodell und die Sprache, damit ich Fehler nachvollziehen kann. Du siehst den Text, bevor du ihn sendest, und kannst ihn ändern oder löschen. Die App selbst sendet nichts.</p>

<h2>8. Deine Rechte</h2>
<p>Du hast nach der DSGVO das Recht auf Auskunft (Art. 15), Berichtigung (Art. 16), Löschung (Art. 17), Einschränkung der Verarbeitung (Art. 18), Datenübertragbarkeit (Art. 20) und Widerspruch (Art. 21). Erteilte Einwilligungen (z. B. Kamera, Mitteilungen, lokales Netz) kannst du jederzeit in den iOS-Einstellungen widerrufen. Da die App keine Daten über dich beim Anbieter speichert, kannst du fast alles selbst in der App einsehen und löschen. Fragen beantworte ich gern per Mail.</p>
<p>Außerdem hast du das Recht, dich bei einer Datenschutz-Aufsichtsbehörde zu beschweren, zum Beispiel bei der Behörde deines Wohnorts oder der Behörde, die für meinen Sitz zuständig ist. Eine Liste der deutschen Aufsichtsbehörden findest du auf bfdi.bund.de.</p>

<h2>9. Kinder</h2>
<p>Die App erhebt von niemandem, auch nicht von Kindern, Daten. Im Kinder-Modus gibt es keine Käufe, kein Teilen, keine Links nach außen, keine Bestenlisten, kein Online-Spielen und keine Mitteilungen. Er lässt sich nur mit Gesichtserkennung oder Gerätecode wieder ausschalten.</p>

<h2>10. Änderungen</h2>
<p>Ändert sich die App so, dass sich diese Erklärung ändert, passe ich sie an und nenne oben das Datum.</p>
""")

DE["impressum"] = ("Impressum", f"""
<h1>Impressum</h1>
<h2>Angaben nach § 5 Digitale-Dienste-Gesetz (DDG)</h2>
<p>{ANSCHRIFT}</p>
<h2>Kontakt</h2>
<p>E-Mail: <a href="mailto:{{{{MAIL}}}}">{{{{MAIL}}}}</a>{{{{TELEFON_ZEILE}}}}</p>
{{{{USTID_BLOCK}}}}
<h2>Verantwortlich für Inhalte (§ 18 Abs. 2 Medienstaatsvertrag)</h2>
<p>{{{{NAME}}}}, Anschrift wie oben.</p>
<h2>Verbraucherstreitbeilegung</h2>
<p>Ich bin nicht bereit und nicht verpflichtet, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen (§ 36 Verbraucherstreitbeilegungsgesetz).</p>
<h2>Haftung für Links</h2>
<p>Diese Seiten und die App verlinken auf fremde Seiten. Auf deren Inhalte habe ich keinen Einfluss und mache sie mir nicht zu eigen. Bei Hinweisen auf Rechtsverstöße entferne ich solche Links.</p>
<h2>Hinweis zum App Store</h2>
<p>Die App „{APP}“ wird über den Apple App Store vertrieben. Apple ist nicht Anbieter dieser App und nicht Ansprechpartner für Fragen zu ihr.</p>
""")

DE["support"] = ("Support", f"""
<h1>Support für „{APP}“</h1>
<p>Fehlt dir ein Spiel oder eine Hausregel, hakt etwas, oder hast du eine Frage? Schreib mir:</p>
<p><strong><a href="mailto:{{{{MAIL}}}}">{{{{MAIL}}}}</a></strong></p>
<p>Ich antworte, so schnell ich kann. Hilfreich für Fehlermeldungen: Gerät (z. B. iPhone 15), iOS-Version, App-Fassung (in der App unter „Über“), was du getan hast und was passiert ist. Schicke bitte keine Spielstände oder persönlichen Angaben, die dafür nicht nötig sind.</p>

<h2>Häufige Fragen</h2>
<h3>Wie bekomme ich meine Spielstände auf ein neues Gerät?</h3>
<p>Melde dich auf allen Geräten mit derselben Apple-ID an und lass iCloud in den iOS-Einstellungen für Partie an. Dann gleicht die App von selbst ab, einen Schalter in der App brauchst du dafür nicht. Die Daten liegen in deiner privaten iCloud, nicht beim Anbieter.</p>
<h3>Wie lösche ich meine Daten?</h3>
<p>In den Einstellungen der App unter „Daten“ siehst du alles und kannst es löschen. Die App zu löschen entfernt alle Daten vom Gerät. War iCloud für Partie an, lösche den Eintrag zusätzlich in den iOS-Einstellungen unter Apple-ID → iCloud → Speicher verwalten.</p>
<h3>Die Kamera liest meine Würfel nicht.</h3>
<p>Lege die Würfel hell und nebeneinander auf eine ruhige Fläche. Prüfe in den iOS-Einstellungen, ob die Kamera für die App erlaubt ist. Alternativ lade ein Foto oder tippe die Augen ein.</p>
<h3>Das zweite Gerät findet das Spielgerät nicht.</h3>
<p>Beide Geräte müssen im selben WLAN oder nahe beieinander sein (Bluetooth an). Erlaube der App in den iOS-Einstellungen den Zugriff auf das lokale Netz und gib auf dem zweiten Gerät den Code ein, der auf dem Spielgerät steht.</p>
<h3>Bestenlisten und Erfolge fehlen.</h3>
<p>Melde dich in den iOS-Einstellungen bei Game Center an. Bestenlisten brauchen eine Internetverbindung.</p>
<h3>Wie ändere ich die Sprache?</h3>
<p>Die App folgt der Sprache, die du in den iOS-Einstellungen für diese App wählst (Deutsch, Englisch, Spanisch, Französisch).</p>
<h3>Ich habe einen Kaffee gekauft und möchte das Geld zurück.</h3>
<p>Käufe laufen über Apple. Eine Erstattung beantragst du bei Apple unter <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</p>

<h2>Weitere Seiten</h2>
<p><a href="datenschutz.html">Datenschutz</a> · <a href="impressum.html">Impressum</a> · <a href="nutzungsbedingungen.html">Nutzungsbedingungen</a></p>
""")

DE["nutzungsbedingungen"] = ("Nutzungsbedingungen", f"""
<h1>Nutzungsbedingungen</h1>
<div class="kurz"><strong>Kurz gesagt:</strong> Für „{APP}“ gilt die Standard-Endnutzer-Lizenzvereinbarung von Apple. Dazu ein paar Hinweise zu dieser App.</div>

<h2>1. Lizenz</h2>
<p>Die App wird über den Apple App Store bezogen. Es gilt die <em>Licensed Application End User License Agreement</em> von Apple (Standard-EULA): <a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/">apple.com/legal/internet-services/itunes/dev/stdeula</a>. Eine eigene Lizenzvereinbarung des Anbieters gibt es nicht.</p>

<h2>2. Hinweise zur App</h2>
<ul>
<li><strong>Kein Echtgeld-Glücksspiel.</strong> Spiele wie „Siebzehn und Vier“ zählen Punkte ohne Geldwert. Man kann nichts gewinnen oder auszahlen lassen; Punkte lassen sich nicht in Geld umtauschen und nicht kaufen.</li>
<li><strong>Keine Werbung, kein Abo, nichts freizuschalten.</strong> Jedes Spiel ist von Anfang an vollständig. Der freiwillige Kaffee-Kauf (falls angeboten) schaltet nichts frei.</li>
<li><strong>Private Nutzung.</strong> Die App ist für den privaten Gebrauch gedacht.</li>
<li><strong>Spielregeln.</strong> Die Regeln sind nach bestem Wissen erklärt. Für Hausregeln und regionale Abweichungen gilt, was am Tisch vereinbart ist.</li>
<li><strong>Fehler und Verfügbarkeit.</strong> Ich pflege die App sorgfältig, kann aber nicht garantieren, dass sie fehlerfrei und jederzeit verfügbar ist. Funktionen wie Game Center, iCloud oder die KI-Funktionen hängen von Diensten und Geräten ab, auf die ich keinen Einfluss habe.</li>
<li><strong>Gesetzliche Rechte bleiben.</strong> Deine gesetzlichen Rechte als Verbraucherin oder Verbraucher werden durch nichts auf dieser Seite eingeschränkt.</li>
</ul>

<h2>3. Support und Datenschutz</h2>
<p>Hilfe findest du unter <a href="support.html">Support</a>, Angaben zur Datenverarbeitung unter <a href="datenschutz.html">Datenschutz</a>, den Anbieter im <a href="impressum.html">Impressum</a>.</p>

<h2>4. Apple</h2>
<p>Apple ist nicht für Support, Wartung oder Gewährleistung der App verantwortlich, soweit das Gesetz nichts anderes bestimmt; Ansprechpartner dafür ist der Anbieter laut Impressum. Apple und seine Tochterunternehmen sind Drittbegünstigte der Lizenzvereinbarung, wie in der Standard-EULA beschrieben.</p>
""")

DE["kaffee"] = ("Kaffee-Hinweise", f"""
<h1>„Spendier mir einen Kaffee“</h1>
<div class="kurz"><strong>Kurz gesagt:</strong> Die App bleibt ohne Werbung und ohne Abo. Wenn sie dir Freude macht, kannst du freiwillig einmalig einen Kaffee spendieren. Das schaltet nichts frei und ist kein Abo.</div>
<p><em>Hinweis: Diese Möglichkeit ist erst sichtbar, wenn sie in der App eingeschaltet und bei Apple angelegt ist.</em></p>

<h2>Wie es funktioniert</h2>
<ul>
<li>Drei Größen zur Auswahl (derzeit 1,99 €, 3,99 € und 7,99 €; den genauen Preis zeigt der App Store in deiner Währung an).</li>
<li>Jeder Kauf ist einmalig und verbraucht sich (kein Abo, keine Verlängerung). Du kannst beliebig oft einen kaufen.</li>
<li>Die Zahlung läuft vollständig über Apple (In-App-Kauf) mit deiner Apple-ID. Der Anbieter erfährt weder Namen noch Zahlungsdaten.</li>
<li>Du bekommst dafür keine Gegenleistung in der App: keine Freischaltung, keinen Vorteil. Es ist ein Dank an den Entwickler.</li>
<li>Im Kinder-Modus wird die Möglichkeit nicht angezeigt.</li>
</ul>

<h2>Rechtliche Hinweise</h2>
<ul>
<li><strong>Kein Spendenbeleg.</strong> Es handelt sich nicht um eine steuerlich abzugsfähige Spende, sondern um ein Trinkgeld an eine Privatperson. Es gibt keine Spendenquittung.</li>
<li><strong>Anbieter</strong> ist {{{{NAME}}}} (siehe <a href="impressum.html">Impressum</a>). Der Kaufvertrag über den In-App-Kauf kommt über den App Store zustande; Rechnung, Zahlung und Abrechnung erledigt Apple.</li>
<li><strong>Rückerstattung und Widerruf.</strong> Weil der Kaffee sofort bereitgestellt wird, gelten die Regeln von Apple zu digitalen Inhalten. Eine Erstattung beantragst du bei Apple: <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</li>
<li><strong>Preise</strong> verstehen sich inklusive gesetzlicher Umsatzsteuer, soweit anfallend; der App Store zeigt den Endpreis.</li>
<li><strong>Datenschutz:</strong> Siehe <a href="datenschutz.html">Datenschutzerklärung</a>.</li>
</ul>
""")

# ---------------------------------------------------------------- ENGLISH
EN = {}

EN["privacy"] = ("Privacy policy", f"""
<h1>Privacy policy</h1>
<div class="kurz"><strong>In short:</strong> The app “{APP}” collects no data about you. There is no account, no advertising, no tracking and no analytics. What you do in the app stays on your device, in your own iCloud (if it is on for Partie on your device) or with Apple (Game Center, App Store). The provider sees none of it.</div>

<h2>1. Controller</h2>
<p>The controller under the General Data Protection Regulation (GDPR) is:</p>
<p>{ANSCHRIFT}<br>Email: <a href="mailto:{{{{MAIL}}}}">{{{{MAIL}}}}</a></p>
<p>There is no data protection officer; the law does not require one here.</p>

<h2>2. What the app does not do</h2>
<ul>
<li>It creates no account and asks for no sign-in.</li>
<li>It shows no ads and uses no advertising identifier.</li>
<li>It does not track you, neither across apps nor across websites.</li>
<li>It contains no analytics, crash-reporting or other third-party libraries.</li>
<li>It talks to no server of the provider. There is none.</li>
</ul>

<h2>3. Data on your device</h2>
<p>Game progress, statistics, achievements, settings and the players you create (name, optionally a profile photo from your photo library) are stored on your device and, if iCloud is on, in your own iCloud (see below). You choose the profile photo through the system photo picker; the app receives only the picture you pick, not access to your library. Under “Data” in the app settings you can see everything and delete it. Deleting the app removes this data from the device (a copy in your iCloud remains, see below).</p>
<p>If you enter names of fellow players, you process them purely privately on your own device.</p>

<h2>4. Features in detail</h2>
<table>
<tr><th>Feature</th><th>What happens</th></tr>
<tr><td>iCloud sync</td><td>If iCloud is on for Partie on your device, the app automatically stores a sync copy in <em>your private iCloud database</em> (CloudKit) so your own devices have the same state. The data lives in your iCloud account at Apple. The provider has no access. You can turn this off at any time in iOS Settings under your name → iCloud.</td></tr>
<tr><td>Game Center</td><td>If you are signed in to Game Center, the app reports high scores and achievements to Apple. You control your display name and visibility in Game Center. Apple processes them under Apple’s privacy rules; the provider receives no data.</td></tr>
<tr><td>Online with friends</td><td>If you invite someone to a game through Game Center or accept an invitation, Apple sets up the connection. Your Game Center display name and the moves of the game go to the people you play with. The provider runs no server for this and receives nothing. Without an invitation, no connection is made.</td></tr>
<tr><td>Challenge friends</td><td>If you challenge someone through Game Center to play the same game, Apple creates a turn-based match for it. It holds only the task (which game, level and starting value), your Game Center display name and your result (for example solved, points or time). The people you invite see this and add their own result. An invitation link contains your game, your display name and a random number, no identifier of you. Apple handles this under its privacy rules; the provider runs no server for it and receives nothing. There are no challenges in Kids Mode.</td></tr>
<tr><td>Camera (reading dice, code at the table)</td><td>The camera is used only when you let it read real dice or scan the code of a table round to join it. The image is analysed on your device, not saved and not sent. You allow or revoke access in iOS Settings.</td></tr>
<tr><td>Second device, table round (local network)</td><td>To read dice with a second device and to play together, devices connect directly with each other (Multipeer, Bonjour on the local network, or Bluetooth/Wi-Fi direct). Only game data is sent (for example the pips read from the dice, game moves), encrypted and only between the devices taking part, not over the internet. Pairing uses a code you enter. Local network access is a system prompt you can decline.</td></tr>
<tr><td>AI features (search, rules chat)</td><td>If your device supports it, the app uses the system language model (Apple Intelligence) <em>on the device itself</em>. Your input does not leave the device for this and does not go to the provider. Without the model, search falls back to simple keywords.</td></tr>
<tr><td>Face recognition (Kids Mode)</td><td>To switch Kids Mode off, the system may ask for Face ID, Touch ID or your passcode. The app learns only “passed” or “failed”, never biometric data.</td></tr>
<tr><td>Notice of a new version</td><td>So that you learn about a new version of the app, the app asks Apple’s public App Store lookup (itunes.apple.com) at most every twelve hours when it opens which version is available there and since when. Only the app’s identifier and your device’s region (for example “DE”) are sent, no information about you or your play, without cookies and without sign-in. As with any internet connection, Apple technically sees your IP address. The answer stays on your device; the provider receives nothing. If a newer version has been in the App Store for at least three days, the app shows a short notice about it once. In Kids Mode and before the introduction is finished, the app does not ask.</td></tr>
<tr><td>Loading new content</td><td>From time to time (at most about every twelve hours) the app asks Apple’s iCloud service for new puzzles and word lists (the public area of CloudKit, not a server of the provider). No information about you, your device or your play is sent, and no sign-in is needed. As with any internet connection, Apple technically sees your IP address. In the same way the provider can temporarily turn off a feature that has a bug. You can turn this off in the app under Settings → Data → “Load new content”.</td></tr>
<tr><td>Backup as a file</td><td>Once a day, if something has changed, the app writes a backup of your data as a file: to your iCloud Drive (folder “Partie”) or, without iCloud Drive, to the app’s folder in “Files”. You can see, copy and delete these files there. The provider has no access to them. You can turn this off in the app under Settings → Data → Backup.</td></tr>
<tr><td>Reading aloud</td><td>When the app reads rules or announcements aloud, it uses the system speech output on your device. Nothing is recorded and nothing is transmitted.</td></tr>
<tr><td>Notifications</td><td>Reminders are scheduled locally on your device. In addition, I may occasionally send short news, for example about a new version. This is off by default. Only if you turn on “News from Partie” in the app under Settings → Notifications does the app create a subscription in the public area of Apple’s iCloud service (CloudKit), and Apple delivers the message through its notification service. Apple links the subscription to a random identifier of your iCloud account that is valid only for this app; I do not learn your name or email address. The news also appears in the app under “Notifications”. There is no server of the provider for this. In Kids Mode there is no news. You can turn the news off there again at any time, and all notifications in iOS Settings.</td></tr>
<tr><td>Widget, Live Activity, search, Shortcuts</td><td>These show or open content of the app using only data on your device (shared app storage between app and widget). Nothing is transmitted to the provider.</td></tr>
<tr><td>Saving to Photos</td><td>If you save a result as an image or video to your photo library, the system asks for your permission first. The app can then only add items and cannot see your existing photos. Nothing is transmitted to the provider.</td></tr>
<tr><td>Sharing and challenge links</td><td>When you share a result or a challenge, you decide where it goes (Messages, Mail …). A link may contain details you entered (for example your display name and your result). They go to the recipient you choose; the provider does not receive them. Shared links may point to this website. If such a link opens in the browser instead of the app, the host GitHub receives the link’s address including these details.</td></tr>
<tr><td>Links to websites</td><td>The app contains links, for example to sources about the origin of games (such as Wikipedia). Tapping one opens your browser; from there the privacy rules of that site apply.</td></tr>
<tr><td>“Buy me a coffee”</td><td>If the app offers this voluntary option, Apple handles the payment (in-app purchase). The provider learns neither your name nor payment details, at most anonymised sales figures in Apple’s reports. See “Coffee tip”.</td></tr>
</table>

<h2>5. Apple as a separate controller</h2>
<p>Apple is itself responsible for the App Store, TestFlight, iCloud, Game Center and payment processing. Apple’s privacy policy applies: <a href="https://www.apple.com/legal/privacy/">apple.com/legal/privacy</a>. If you have agreed in iOS Settings to share analytics with developers, Apple provides the developer with aggregated, non-personal usage and sales reports.</p>

<h2>6. This website</h2>
<p>These pages (privacy, legal notice, support …) are hosted on GitHub Pages (GitHub Inc., a Microsoft subsidiary, USA). When you open them, the host processes technically necessary connection data in server logs, in particular your IP address, date and time, page requested and browser details. The legal basis is Art. 6(1)(f) GDPR (interest in providing the pages securely and reliably). A transfer to the USA may occur; GitHub refers to the EU-US Data Privacy Framework and standard contractual clauses. More: <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub General Privacy Statement</a>.</p>
<p>These pages set no cookies, load no third-party scripts, fonts or maps, and use no analytics.</p>

<h2>7. Contact by email</h2>
<p>If you write to me, I process your email address and message to reply (Art. 6(1)(b) or (f) GDPR). I delete the message once the matter is settled and no retention duty applies. Please do not send game data or sensitive details that your request does not need.</p>
<p>The row “Send feedback” in the app opens your mail app with a prepared message. It contains the app version, the iOS version, the device model and the language so that I can reproduce problems. You see the text before you send it and can change or delete it. The app itself sends nothing.</p>

<h2>8. Your rights</h2>
<p>Under the GDPR you have the right of access (Art. 15), rectification (Art. 16), erasure (Art. 17), restriction of processing (Art. 18), data portability (Art. 20) and objection (Art. 21). You can withdraw consents (for example camera, notifications, local network) at any time in iOS Settings. Since the app stores no data about you with the provider, you can see and delete almost everything yourself in the app. I am happy to answer questions by email.</p>
<p>You also have the right to lodge a complaint with a data protection supervisory authority, for example in your place of residence or the authority responsible for my place of business.</p>

<h2>9. Children</h2>
<p>The app collects data from nobody, children included. In Kids Mode there are no purchases, no sharing, no outbound links, no leaderboards, no online play and no notifications. It can only be switched off with face recognition or the device passcode.</p>

<h2>10. Changes</h2>
<p>If the app changes in a way that changes this policy, I will update it and show the date above.</p>
""")

EN["legal-notice"] = ("Legal notice", f"""
<h1>Legal notice</h1>
<h2>Information under § 5 Digitale-Dienste-Gesetz (German Digital Services Act)</h2>
<p>{ANSCHRIFT}<br>Germany</p>
<h2>Contact</h2>
<p>Email: <a href="mailto:{{{{MAIL}}}}">{{{{MAIL}}}}</a>{{{{TELEFON_ZEILE_EN}}}}</p>
{{{{USTID_BLOCK_EN}}}}
<h2>Responsible for content (§ 18(2) Medienstaatsvertrag)</h2>
<p>{{{{NAME}}}}, address as above.</p>
<h2>Consumer dispute resolution</h2>
<p>I am neither willing nor obliged to take part in dispute resolution proceedings before a consumer arbitration board (§ 36 VSBG).</p>
<h2>Liability for links</h2>
<p>These pages and the app link to third-party sites. I have no influence over their content and do not adopt it as my own. If I am told of legal violations, I remove such links.</p>
<h2>App Store</h2>
<p>The app “{APP}” is distributed through the Apple App Store. Apple is not the provider of this app and is not the contact for questions about it.</p>
""")

EN["support"] = ("Support", f"""
<h1>Support for “{APP}”</h1>
<p>Missing a game or a house rule, something broken, or a question? Write to me:</p>
<p><strong><a href="mailto:{{{{MAIL}}}}">{{{{MAIL}}}}</a></strong></p>
<p>I reply as soon as I can. For bug reports it helps to include your device (e.g. iPhone 15), iOS version, app version (in the app under “About”), what you did and what happened. Please do not send game data or personal details that are not needed.</p>

<h2>Frequently asked questions</h2>
<h3>How do I move my progress to a new device?</h3>
<p>Sign in with the same Apple ID on all devices and leave iCloud on for Partie in iOS Settings. The app then syncs automatically; there is no switch for this in the app. The data lives in your private iCloud, not with the provider.</p>
<h3>How do I delete my data?</h3>
<p>Under “Data” in the app settings you can see everything and delete it. Deleting the app removes all data from the device. If iCloud was on for Partie, also remove the entry in iOS Settings → Apple ID → iCloud → Manage Storage.</p>
<h3>The camera does not read my dice.</h3>
<p>Place the dice side by side on a calm surface in good light. Check in iOS Settings that the camera is allowed for the app. Alternatively load a photo or enter the pips by tapping.</p>
<h3>The second device does not find the game device.</h3>
<p>Both devices must be on the same Wi-Fi or close to each other (Bluetooth on). Allow local network access for the app in iOS Settings and enter the code shown on the game device.</p>
<h3>Leaderboards and achievements are missing.</h3>
<p>Sign in to Game Center in iOS Settings. Leaderboards need an internet connection.</p>
<h3>How do I change the language?</h3>
<p>The app follows the language you choose for it in iOS Settings (German, English, Spanish, French).</p>
<h3>I bought a coffee and want my money back.</h3>
<p>Purchases go through Apple. Request a refund from Apple at <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</p>

<h2>More pages</h2>
<p><a href="privacy.html">Privacy</a> · <a href="legal-notice.html">Legal notice</a> · <a href="terms.html">Terms of use</a></p>
""")

EN["terms"] = ("Terms of use", f"""
<h1>Terms of use</h1>
<div class="kurz"><strong>In short:</strong> “{APP}” is covered by Apple’s standard end-user license agreement. A few notes about this app follow.</div>

<h2>1. License</h2>
<p>The app is obtained through the Apple App Store. Apple’s <em>Licensed Application End User License Agreement</em> (standard EULA) applies: <a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/">apple.com/legal/internet-services/itunes/dev/stdeula</a>. The provider has no separate license agreement.</p>

<h2>2. Notes about the app</h2>
<ul>
<li><strong>No real-money gambling.</strong> Games such as “Siebzehn und Vier” (a twenty-one style game) count points with no monetary value. You cannot win or cash out anything; points cannot be exchanged for money and cannot be bought.</li>
<li><strong>No ads, no subscription, nothing to unlock.</strong> Every game is complete from the start. The voluntary coffee tip (if offered) unlocks nothing.</li>
<li><strong>Private use.</strong> The app is meant for private use.</li>
<li><strong>Game rules.</strong> Rules are explained to the best of my knowledge. For house rules and regional variants, what you agree at the table applies.</li>
<li><strong>Errors and availability.</strong> I maintain the app with care but cannot guarantee that it is error-free and always available. Features such as Game Center, iCloud or the AI features depend on services and devices beyond my control.</li>
<li><strong>Your statutory rights remain.</strong> Nothing on this page limits your statutory rights as a consumer.</li>
</ul>

<h2>3. Support and privacy</h2>
<p>Help is on the <a href="support.html">support page</a>, data processing is described in the <a href="privacy.html">privacy policy</a>, and the provider is named in the <a href="legal-notice.html">legal notice</a>.</p>

<h2>4. Apple</h2>
<p>Apple is not responsible for support, maintenance or warranty of the app, except as required by law; the contact for these is the provider named in the legal notice. Apple and its subsidiaries are third-party beneficiaries of the license agreement as described in the standard EULA.</p>
""")

EN["coffee"] = ("Coffee tip", f"""
<h1>“Buy me a coffee”</h1>
<div class="kurz"><strong>In short:</strong> The app stays free of ads and subscriptions. If you enjoy it, you can voluntarily leave a one-time coffee tip. It unlocks nothing and is not a subscription.</div>
<p><em>Note: This option only becomes visible once it is switched on in the app and set up with Apple.</em></p>

<h2>How it works</h2>
<ul>
<li>Three sizes (currently €1.99, €3.99 and €7.99; the App Store shows the exact price in your currency).</li>
<li>Each purchase is one-time and consumable (no subscription, no renewal). You can buy as many as you like.</li>
<li>Payment is handled entirely by Apple (in-app purchase) with your Apple ID. The provider learns neither your name nor payment details.</li>
<li>You get nothing in return in the app: no unlock, no advantage. It is a thank-you to the developer.</li>
<li>In Kids Mode the option is not shown.</li>
</ul>

<h2>Legal notes</h2>
<ul>
<li><strong>Not a donation receipt.</strong> This is not a tax-deductible donation but a tip to a private individual. No donation receipt is issued.</li>
<li><strong>Provider</strong> is {{{{NAME}}}} (see <a href="legal-notice.html">legal notice</a>). The in-app purchase contract is concluded through the App Store; invoicing, payment and billing are handled by Apple.</li>
<li><strong>Refunds and withdrawal.</strong> Because the coffee is delivered immediately, Apple’s rules for digital content apply. Request a refund from Apple: <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</li>
<li><strong>Prices</strong> include statutory VAT where applicable; the App Store shows the final price.</li>
<li><strong>Privacy:</strong> see the <a href="privacy.html">privacy policy</a>.</li>
</ul>
""")

# ---------------------------------------------------------------- ESPAÑOL (nur Datenschutz und Support)
# Übersetzung der deutschen Fassung. Maßgeblich bleibt bei Abweichungen die deutsche Seite (steht so im Text).
ES = {}

ES["privacidad"] = ("Política de privacidad", f"""
<h1>Política de privacidad</h1>
<div class="kurz"><strong>En pocas palabras:</strong> la app «{APP}» no recopila datos sobre ti. No hay cuenta, ni publicidad, ni seguimiento, ni analítica. Lo que haces en la app se queda en tu dispositivo, en tu propio iCloud (si está activado para Partie en tu dispositivo) o en Apple (Game Center, App Store). El proveedor no ve nada de ello.</div>
<p><em>Esta página es una traducción. En caso de discrepancia prevalece la <a href="../de/datenschutz.html" hreflang="de">versión alemana</a>.</em></p>

<h2>1. Responsable</h2>
<p>El responsable del tratamiento según el Reglamento General de Protección de Datos (RGPD) es:</p>
<p>{ANSCHRIFT}<br>Alemania<br>Correo: <a href="mailto:{{{{MAIL}}}}">{{{{MAIL}}}}</a></p>
<p>No hay delegado de protección de datos; la ley no lo exige en este caso.</p>

<h2>2. Lo que la app no hace</h2>
<ul>
<li>No crea ninguna cuenta ni pide que inicies sesión.</li>
<li>No muestra publicidad ni usa identificadores publicitarios.</li>
<li>No te rastrea, ni entre apps ni entre sitios web.</li>
<li>No contiene bibliotecas de analítica, de informes de fallos ni de terceros.</li>
<li>No se comunica con ningún servidor del proveedor. No existe ninguno.</li>
</ul>

<h2>3. Datos en tu dispositivo</h2>
<p>Las partidas, las estadísticas, los logros, los ajustes y los jugadores que creas (nombre y, si quieres, una foto de perfil) se guardan en tu dispositivo y, si iCloud está activado, en tu propio iCloud (véase abajo). La foto la eliges tú con el selector de fotos del sistema; la app recibe solo la imagen elegida, no acceso a tu fototeca. En «Datos», dentro de los ajustes de la app, puedes verlo todo y borrarlo. Si eliminas la app, estos datos desaparecen del dispositivo (la copia en tu iCloud se conserva, véase abajo).</p>
<p>Si introduces nombres de otras personas que juegan contigo, los tratas de forma puramente privada en tu dispositivo.</p>

<h2>4. Las funciones, una a una</h2>
<table>
<tr><th>Función</th><th>Qué ocurre</th></tr>
<tr><td>Sincronización con iCloud</td><td>Si iCloud está activado para Partie en tu dispositivo, la app guarda automáticamente una copia en <em>tu base de datos privada de iCloud</em> (CloudKit) para que tus dispositivos tengan el mismo estado. Los datos están en tu cuenta de iCloud en Apple. El proveedor no tiene acceso. Puedes desactivarlo en cualquier momento en Ajustes de iOS, en tu nombre → iCloud.</td></tr>
<tr><td>Game Center</td><td>Si has iniciado sesión en Game Center, la app envía a Apple tus mejores marcas y logros. Tú decides tu nombre visible y tu visibilidad en Game Center. Apple los trata según sus normas de privacidad; el proveedor no recibe datos.</td></tr>
<tr><td>En línea con amigos</td><td>Si invitas a alguien a una partida mediante Game Center o aceptas una invitación, Apple establece la conexión. Tu nombre visible de Game Center y las jugadas llegan a las personas con las que juegas. El proveedor no tiene ningún servidor para ello y no recibe nada. Sin invitación no hay conexión.</td></tr>
<tr><td>Retar a amigos</td><td>Si retas a alguien mediante Game Center a jugar la misma partida, Apple crea para ello una partida por turnos. Solo contiene la tarea (qué juego, nivel y valor inicial), tu nombre visible de Game Center y tu resultado (por ejemplo, resuelto, puntos o tiempo). Las personas invitadas lo ven y añaden su propio resultado. Un enlace de invitación contiene tu juego, tu nombre visible y un número aleatorio, ningún identificador tuyo. Apple lo gestiona según sus normas de privacidad; el proveedor no tiene ningún servidor para ello y no recibe nada. En el modo infantil no hay retos.</td></tr>
<tr><td>Cámara (leer dados, código de la mesa)</td><td>La cámara solo se usa cuando le pides que lea dados reales o cuando escaneas el código de una mesa para unirte. La imagen se analiza en tu dispositivo, no se guarda ni se envía. Puedes permitir o retirar el acceso en los Ajustes de iOS.</td></tr>
<tr><td>Segundo dispositivo, mesa compartida (red local)</td><td>Para leer dados con un segundo dispositivo y para jugar juntos, los dispositivos se conectan directamente entre sí (red local, Bluetooth o Wi-Fi directo). Solo se envían datos de la partida (por ejemplo, los puntos leídos o las jugadas), cifrados y solo entre los dispositivos participantes, no por internet. El emparejamiento se hace con un código que introduces. El acceso a la red local es un permiso del sistema que puedes denegar.</td></tr>
<tr><td>Funciones de IA (búsqueda, preguntas sobre las reglas)</td><td>Si tu dispositivo lo admite, la app usa el modelo de lenguaje del sistema (Apple Intelligence) <em>en el propio dispositivo</em>. Lo que escribes no sale del dispositivo y no llega al proveedor. Sin ese modelo, la búsqueda funciona con palabras clave sencillas.</td></tr>
<tr><td>Reconocimiento facial (modo infantil)</td><td>Para desactivar el modo infantil, el sistema puede pedir Face ID, Touch ID o el código del dispositivo. La app solo sabe si se ha superado o no, nunca recibe datos biométricos.</td></tr>
<tr><td>Aviso de una nueva versión</td><td>Para que te enteres de una nueva versión de la app, al abrirse la app consulta como máximo cada doce horas la búsqueda pública del App Store de Apple (itunes.apple.com) para saber qué versión hay disponible y desde cuándo. Solo se envían el identificador de la app y la región de tu dispositivo (por ejemplo «ES»), ninguna información sobre ti ni tu forma de jugar, sin cookies y sin iniciar sesión. Como en toda conexión a internet, Apple ve técnicamente tu dirección IP. La respuesta se queda en tu dispositivo; el proveedor no recibe nada. Si una versión más reciente lleva al menos tres días en el App Store, la app muestra una vez un breve aviso. En el modo infantil y antes de terminar la introducción, la app no consulta.</td></tr>
<tr><td>Cargar contenido nuevo</td><td>De vez en cuando (como máximo cada doce horas, aproximadamente) la app pregunta al servicio iCloud de Apple si hay nuevos pasatiempos y listas de palabras (zona pública de CloudKit, no un servidor del proveedor). No se envía información sobre ti, tu dispositivo ni tu forma de jugar, y no hace falta iniciar sesión. Como en toda conexión a internet, Apple ve técnicamente tu dirección IP. Por la misma vía el proveedor puede desactivar temporalmente una función que tenga un error. Puedes desactivarlo en la app, en Ajustes → Datos → «Cargar contenido nuevo».</td></tr>
<tr><td>Copia de seguridad en un archivo</td><td>Una vez al día, si algo ha cambiado, la app guarda una copia de tus datos en un archivo: en tu iCloud Drive (carpeta «Partie») o, sin iCloud Drive, en la carpeta de la app en «Archivos». Allí puedes verlas, copiarlas y borrarlas. El proveedor no tiene acceso. Puedes desactivarlo en la app, en Ajustes → Datos → Copia de seguridad.</td></tr>
<tr><td>Lectura en voz alta</td><td>Cuando la app lee en voz alta reglas o avisos, usa la voz del sistema en tu dispositivo. No se graba ni se transmite nada.</td></tr>
<tr><td>Notificaciones</td><td>Los recordatorios se programan localmente en tu dispositivo. Además, de vez en cuando puedo enviar novedades breves, por ejemplo sobre una nueva versión. Esto está desactivado de forma predeterminada. Solo si activas «Novedades de Partie» en la app, en Ajustes → Notificaciones, la app crea una suscripción en la zona pública del servicio iCloud de Apple (CloudKit), y Apple entrega el mensaje a través de su servicio de notificaciones. Apple vincula la suscripción a un identificador aleatorio de tu cuenta de iCloud válido solo para esta app; no conozco tu nombre ni tu dirección de correo. Las novedades también aparecen en la app, en «Notificaciones». No hay ningún servidor propio del proveedor. En el modo infantil no hay novedades. Puedes volver a desactivarlas allí en cualquier momento, y todas las notificaciones en los Ajustes de iOS.</td></tr>
<tr><td>Widget, Actividad en Vivo, búsqueda, Atajos</td><td>Muestran o abren contenido de la app usando solo datos de tu dispositivo (almacenamiento compartido entre la app y el widget). No se transmite nada al proveedor.</td></tr>
<tr><td>Guardar en Fotos</td><td>Si guardas un resultado como imagen o vídeo en tu fototeca, el sistema te pide permiso antes. La app solo puede añadir elementos y no ve tus fotos existentes. No se transmite nada al proveedor.</td></tr>
<tr><td>Compartir y enlaces de reto</td><td>Cuando compartes un resultado o un reto, tú decides adónde va (Mensajes, Mail…). Un enlace puede contener datos que has introducido (por ejemplo, tu nombre visible y tu resultado). Llegan a quien tú elijas; el proveedor no los recibe. Los enlaces compartidos pueden llevar a este sitio web. Si un enlace así se abre en el navegador y no en la app, el proveedor de alojamiento GitHub recibe la dirección del enlace con esos datos.</td></tr>
<tr><td>Enlaces a sitios web</td><td>La app contiene enlaces, por ejemplo a fuentes sobre el origen de los juegos (como Wikipedia). Al tocar uno se abre el navegador; a partir de ahí se aplican las normas de privacidad de ese sitio.</td></tr>
<tr><td>«Invítame a un café»</td><td>Si la app ofrece esta opción voluntaria, Apple gestiona el pago (compra dentro de la app). El proveedor no conoce tu nombre ni tus datos de pago; como mucho, cifras de ventas anónimas en los informes de Apple.</td></tr>
</table>

<h2>5. Apple como responsable independiente</h2>
<p>Apple es responsable por sí misma del App Store, TestFlight, iCloud, Game Center y la gestión de pagos. Se aplica la política de privacidad de Apple: <a href="https://www.apple.com/legal/privacy/">apple.com/legal/privacy</a>. Si has aceptado en los Ajustes de iOS compartir datos de análisis con los desarrolladores, Apple facilita al proveedor informes de ventas y de uso agregados y no personales.</p>

<h2>6. Este sitio web</h2>
<p>Estas páginas están alojadas en GitHub Pages (GitHub Inc., filial de Microsoft, EE. UU.). Al abrirlas, el alojamiento trata en sus registros los datos de conexión técnicamente necesarios, en particular tu dirección IP, la fecha y la hora, la página solicitada y los datos del navegador. La base jurídica es el art. 6.1 f) del RGPD (interés en ofrecer las páginas de forma segura y estable). Puede haber una transferencia a EE. UU.; GitHub se remite al Marco de Privacidad de Datos UE-EE. UU. o a cláusulas contractuales tipo. Más información: <a href="https://docs.github.com/site-policy/privacy-policies/github-general-privacy-statement">declaración de privacidad de GitHub</a>.</p>
<p>Estas páginas no usan cookies, no cargan scripts, fuentes ni mapas de terceros y no usan analítica.</p>

<h2>7. Contacto por correo</h2>
<p>Si me escribes, trato tu dirección de correo y tu mensaje para responderte (art. 6.1 b) o f) del RGPD). Borro el mensaje cuando el asunto está resuelto y no hay obligación de conservarlo. Por favor, no envíes partidas ni datos sensibles que tu consulta no necesite.</p>
<p>La fila «Enviar comentarios» de la app abre tu programa de correo con un mensaje preparado. Contiene la versión de la app, la versión de iOS, el modelo del dispositivo y el idioma, para que pueda reproducir los problemas. Ves el texto antes de enviarlo y puedes cambiarlo o borrarlo. La app no envía nada por sí misma.</p>

<h2>8. Tus derechos</h2>
<p>Según el RGPD tienes derecho de acceso (art. 15), rectificación (art. 16), supresión (art. 17), limitación del tratamiento (art. 18), portabilidad (art. 20) y oposición (art. 21). Puedes retirar en cualquier momento los permisos concedidos (por ejemplo cámara, notificaciones, red local) en los Ajustes de iOS. Como la app no guarda datos sobre ti en poder del proveedor, casi todo lo puedes ver y borrar tú en la app. Respondo con gusto a tus preguntas por correo.</p>
<p>También tienes derecho a presentar una reclamación ante una autoridad de protección de datos, por ejemplo la de tu lugar de residencia (en España, la Agencia Española de Protección de Datos) o la competente para mi domicilio.</p>

<h2>9. Menores</h2>
<p>La app no recopila datos de nadie, tampoco de menores. En el modo infantil no hay compras, ni compartir, ni enlaces externos, ni clasificaciones, ni juego en línea, ni notificaciones. Solo se desactiva con reconocimiento facial o con el código del dispositivo.</p>

<h2>10. Cambios</h2>
<p>Si la app cambia de forma que cambie esta política, la actualizaré e indicaré la fecha.</p>
""")

ES["soporte"] = ("Soporte", f"""
<h1>Soporte de «{APP}»</h1>
<p>¿Echas en falta un juego o una regla de la casa, algo no funciona o tienes una pregunta? Escríbeme (en alemán, inglés o español):</p>
<p><strong><a href="mailto:{{{{MAIL}}}}">{{{{MAIL}}}}</a></strong></p>
<p>Respondo en cuanto puedo. Para informar de un error ayuda indicar: dispositivo (p. ej. iPhone 15), versión de iOS, versión de la app (en la app, en «Acerca de»), qué hiciste y qué pasó. Por favor, no envíes partidas ni datos personales que no hagan falta.</p>

<h2>Preguntas frecuentes</h2>
<h3>¿Cómo paso mis partidas a un dispositivo nuevo?</h3>
<p>Inicia sesión con el mismo Apple ID en todos los dispositivos y deja iCloud activado para Partie en Ajustes de iOS. La app se sincroniza entonces automáticamente; en la app no hay ningún interruptor para ello. Los datos están en tu iCloud privado, no en poder del proveedor.</p>
<h3>¿Cómo borro mis datos?</h3>
<p>En «Datos», dentro de los ajustes de la app, lo ves todo y puedes borrarlo. Eliminar la app borra todos los datos del dispositivo. Si iCloud estaba activado para Partie, borra además la entrada en Ajustes de iOS → Apple ID → iCloud → Gestionar almacenamiento.</p>
<h3>La cámara no lee mis dados.</h3>
<p>Coloca los dados uno junto a otro sobre una superficie lisa y con buena luz. Comprueba en los Ajustes de iOS que la app tiene permiso para usar la cámara. También puedes introducir los puntos a mano.</p>
<h3>El segundo dispositivo no encuentra el dispositivo de juego.</h3>
<p>Los dos dispositivos deben estar en la misma red Wi-Fi o cerca uno del otro (Bluetooth activado). Permite a la app el acceso a la red local en los Ajustes de iOS e introduce el código que aparece en el dispositivo de juego.</p>
<h3>Faltan las clasificaciones y los logros.</h3>
<p>Inicia sesión en Game Center en los Ajustes de iOS. Las clasificaciones necesitan conexión a internet.</p>
<h3>¿Cómo cambio el idioma?</h3>
<p>La app usa el idioma que elijas para ella en los Ajustes de iOS (alemán, inglés, español, francés).</p>

<h2>Más páginas</h2>
<p><a href="privacidad.html">Privacidad</a> · <a href="../en/legal-notice.html" hreflang="en">Aviso legal (en inglés)</a> · <a href="../en/terms.html" hreflang="en">Condiciones de uso (en inglés)</a></p>
""")

# ---------------------------------------------------------------- FRANÇAIS (nur Datenschutz und Support)
# Anrede „tu“ wie in der App (TONFALL.md, Regel 1). Beschriftungen wie in Texte/fr.json.
FR = {}

FR["confidentialite"] = ("Politique de confidentialité", f"""
<h1>Politique de confidentialité</h1>
<div class="kurz"><strong>En bref :</strong> l’app « {APP} » ne collecte aucune donnée sur toi. Pas de compte, pas de publicité, pas de suivi, pas de mesure d’audience. Ce que tu fais dans l’app reste sur ton appareil, dans ton propre iCloud (s’il est activé pour Partie sur ton appareil) ou chez Apple (Game Center, App Store). L’éditeur n’en voit rien.</div>
<p><em>Cette page est une traduction. En cas de divergence, la <a href="../de/datenschutz.html" hreflang="de">version allemande</a> fait foi.</em></p>

<h2>1. Responsable du traitement</h2>
<p>Le responsable du traitement au sens du Règlement général sur la protection des données (RGPD) est :</p>
<p>{ANSCHRIFT}<br>Allemagne<br>E-mail : <a href="mailto:{{{{MAIL}}}}">{{{{MAIL}}}}</a></p>
<p>Il n’y a pas de délégué à la protection des données ; la loi ne l’impose pas ici.</p>

<h2>2. Ce que l’app ne fait pas</h2>
<ul>
<li>Elle ne crée aucun compte et ne demande aucune connexion.</li>
<li>Elle n’affiche aucune publicité et n’utilise aucun identifiant publicitaire.</li>
<li>Elle ne te suit pas, ni entre les apps ni entre les sites web.</li>
<li>Elle ne contient aucune bibliothèque de mesure d’audience, de rapport de plantage ni aucune bibliothèque tierce.</li>
<li>Elle ne communique avec aucun serveur de l’éditeur. Il n’y en a pas.</li>
</ul>

<h2>3. Données sur ton appareil</h2>
<p>Les parties, les statistiques, les succès, les réglages et les joueurs que tu crées (nom et, si tu le souhaites, une photo de profil) sont enregistrés sur ton appareil et, si iCloud est activé, dans ton propre iCloud (voir ci-dessous). Tu choisis la photo avec le sélecteur de photos du système ; l’app ne reçoit que l’image choisie, pas l’accès à ta photothèque. Dans « Données », dans les réglages de l’app, tu peux tout voir et tout effacer. Si tu supprimes l’app, ces données disparaissent de l’appareil (la copie dans ton iCloud est conservée, voir ci-dessous).</p>
<p>Si tu saisis le nom d’autres personnes qui jouent avec toi, tu les traites à titre purement privé sur ton appareil.</p>

<h2>4. Les fonctions en détail</h2>
<table>
<tr><th>Fonction</th><th>Ce qui se passe</th></tr>
<tr><td>Synchronisation iCloud</td><td>Si iCloud est activé pour Partie sur ton appareil, l’app enregistre automatiquement une copie dans <em>ta base de données iCloud privée</em> (CloudKit) pour que tes appareils aient le même état. Les données se trouvent dans ton compte iCloud chez Apple. L’éditeur n’y a pas accès. Tu peux désactiver cela à tout moment dans les Réglages d’iOS, sous ton nom → iCloud.</td></tr>
<tr><td>Game Center</td><td>Si tu es connecté à Game Center, l’app transmet à Apple tes meilleurs scores et tes succès. Tu choisis ton nom affiché et ta visibilité dans Game Center. Apple les traite selon ses règles de confidentialité ; l’éditeur ne reçoit aucune donnée.</td></tr>
<tr><td>En ligne avec des amis</td><td>Si tu invites quelqu’un à une partie via Game Center ou si tu acceptes une invitation, Apple établit la connexion. Ton nom affiché dans Game Center et les coups joués sont transmis aux personnes avec qui tu joues. L’éditeur n’exploite aucun serveur pour cela et ne reçoit rien. Sans invitation, aucune connexion n’a lieu.</td></tr>
<tr><td>Défier des amis</td><td>Si tu défies quelqu’un via Game Center de jouer la même partie, Apple crée pour cela une partie au tour par tour. Elle ne contient que la tâche (quel jeu, niveau et valeur de départ), ton nom affiché dans Game Center et ton résultat (par exemple réussi, points ou temps). Les personnes invitées le voient et ajoutent leur propre résultat. Un lien d’invitation contient ton jeu, ton nom affiché et un nombre aléatoire, aucun identifiant te concernant. Apple gère cela selon ses règles de confidentialité ; l’éditeur n’exploite aucun serveur pour cela et ne reçoit rien. En mode enfant, il n’y a pas de défis.</td></tr>
<tr><td>Appareil photo (lecture des dés, code de la table)</td><td>L’appareil photo n’est utilisé que lorsque tu lui fais lire de vrais dés ou que tu scannes le code d’une table pour la rejoindre. L’image est analysée sur ton appareil, elle n’est ni enregistrée ni envoyée. Tu autorises ou retires l’accès dans les Réglages d’iOS.</td></tr>
<tr><td>Deuxième appareil, partie à table (réseau local)</td><td>Pour lire les dés avec un deuxième appareil et pour jouer ensemble, les appareils se connectent directement entre eux (réseau local, Bluetooth ou Wi-Fi direct). Seules des données de jeu sont transmises (par exemple les points lus ou les coups joués), chiffrées et uniquement entre les appareils concernés, pas par internet. Le jumelage se fait avec un code que tu saisis. L’accès au réseau local est une autorisation du système que tu peux refuser.</td></tr>
<tr><td>Fonctions d’IA (recherche, questions sur les règles)</td><td>Si ton appareil le permet, l’app utilise le modèle de langage du système (Apple Intelligence) <em>directement sur l’appareil</em>. Ce que tu saisis ne quitte pas l’appareil et n’est pas transmis à l’éditeur. Sans ce modèle, la recherche fonctionne avec de simples mots-clés.</td></tr>
<tr><td>Reconnaissance faciale (mode enfant)</td><td>Pour désactiver le mode enfant, le système peut demander Face ID, Touch ID ou le code de l’appareil. L’app sait seulement si la vérification a réussi ou non, elle ne reçoit jamais de données biométriques.</td></tr>
<tr><td>Avis de nouvelle version</td><td>Pour que tu sois informé d’une nouvelle version de l’app, l’app interroge à l’ouverture, au plus toutes les douze heures, la recherche publique de l’App Store d’Apple (itunes.apple.com) pour savoir quelle version y est disponible et depuis quand. Seuls l’identifiant de l’app et la région de ton appareil (par exemple « FR ») sont envoyés, aucune information sur toi ou ta façon de jouer, sans cookies et sans connexion à un compte. Comme pour toute connexion internet, Apple voit techniquement ton adresse IP. La réponse reste sur ton appareil ; l’éditeur ne reçoit rien. Si une version plus récente est dans l’App Store depuis au moins trois jours, l’app affiche une fois un court avis. En mode enfant et avant la fin de l’introduction, l’app ne fait pas cette demande.</td></tr>
<tr><td>Chargement de nouveau contenu</td><td>De temps en temps (au plus toutes les douze heures environ), l’app demande au service iCloud d’Apple s’il existe de nouvelles énigmes et listes de mots (zone publique de CloudKit, pas un serveur de l’éditeur). Aucune information sur toi, ton appareil ou ta façon de jouer n’est envoyée, et aucune connexion à un compte n’est nécessaire. Comme pour toute connexion internet, Apple voit techniquement ton adresse IP. Par la même voie, l’éditeur peut désactiver temporairement une fonction qui a un défaut. Tu peux désactiver cela dans l’app, dans Réglages → Données → « Charger du nouveau contenu ».</td></tr>
<tr><td>Sauvegarde dans un fichier</td><td>Une fois par jour, si quelque chose a changé, l’app enregistre une sauvegarde de tes données dans un fichier : dans ton iCloud Drive (dossier « Partie ») ou, sans iCloud Drive, dans le dossier de l’app dans « Fichiers ». Tu peux les y voir, les copier et les supprimer. L’éditeur n’y a pas accès. Tu peux désactiver cela dans l’app, dans Réglages → Données → Sauvegarde.</td></tr>
<tr><td>Lecture à voix haute</td><td>Lorsque l’app lit à voix haute des règles ou des annonces, elle utilise la synthèse vocale du système sur ton appareil. Rien n’est enregistré ni transmis.</td></tr>
<tr><td>Notifications</td><td>Les rappels sont programmés localement sur ton appareil. En outre, je peux de temps en temps envoyer de courtes nouvelles, par exemple sur une nouvelle version. C’est désactivé par défaut. Ce n’est que si tu actives « Nouveautés de Partie » dans l’app, sous Réglages → Notifications, que l’app crée un abonnement dans la zone publique du service iCloud d’Apple (CloudKit), et Apple remet le message via son service de notifications. Apple relie l’abonnement à un identifiant aléatoire de ton compte iCloud, valable uniquement pour cette app ; je ne connais ni ton nom ni ton adresse e-mail. Les nouvelles apparaissent aussi dans l’app, sous « Notifications ». Il n’y a pas de serveur propre au fournisseur. En mode enfants, il n’y a pas de nouvelles. Tu peux les désactiver à nouveau à tout moment au même endroit, et toutes les notifications dans les Réglages d’iOS.</td></tr>
<tr><td>Widget, Activité en direct, recherche, Raccourcis</td><td>Ils affichent ou ouvrent des contenus de l’app en utilisant uniquement des données de ton appareil (stockage partagé entre l’app et le widget). Rien n’est transmis au fournisseur.</td></tr>
<tr><td>Enregistrer dans Photos</td><td>Si tu enregistres un résultat sous forme d’image ou de vidéo dans ta photothèque, le système te demande d’abord l’autorisation. L’app peut alors seulement ajouter des éléments et ne voit pas tes photos existantes. Rien n’est transmis à l’éditeur.</td></tr>
<tr><td>Partage et liens de défi</td><td>Lorsque tu partages un résultat ou un défi, tu décides où il va (Messages, Mail…). Un lien peut contenir des informations que tu as saisies (par exemple ton nom affiché et ton résultat). Elles parviennent au destinataire que tu choisis ; l’éditeur ne les reçoit pas. Les liens partagés peuvent mener à ce site web. Si un tel lien s’ouvre dans le navigateur et non dans l’app, l’hébergeur GitHub reçoit l’adresse du lien avec ces informations.</td></tr>
<tr><td>Liens vers des sites web</td><td>L’app contient des liens, par exemple vers des sources sur l’origine des jeux (comme Wikipédia). Si tu en touches un, il s’ouvre dans le navigateur ; les règles de confidentialité de ce site s’appliquent alors.</td></tr>
<tr><td>« Offre-moi un café »</td><td>Si l’app propose cette possibilité facultative, Apple gère le paiement (achat intégré). L’éditeur ne connaît ni ton nom ni tes données de paiement ; tout au plus des chiffres de vente anonymes dans les rapports d’Apple.</td></tr>
</table>

<h2>5. Apple, responsable distinct</h2>
<p>Apple est elle-même responsable de l’App Store, de TestFlight, d’iCloud, de Game Center et du traitement des paiements. La politique de confidentialité d’Apple s’applique : <a href="https://www.apple.com/legal/privacy/">apple.com/legal/privacy</a>. Si tu as accepté dans les Réglages d’iOS de partager des données d’analyse avec les développeurs, Apple fournit à l’éditeur des rapports de vente et d’utilisation agrégés et non personnels.</p>

<h2>6. Ce site web</h2>
<p>Ces pages sont hébergées sur GitHub Pages (GitHub Inc., filiale de Microsoft, États-Unis). Lorsque tu les ouvres, l’hébergeur traite dans ses journaux les données de connexion techniquement nécessaires, notamment ton adresse IP, la date et l’heure, la page demandée et les informations du navigateur. La base juridique est l’art. 6, par. 1, point f) du RGPD (intérêt à fournir les pages de façon sûre et stable). Un transfert vers les États-Unis peut avoir lieu ; GitHub se réfère au Cadre de protection des données UE-États-Unis ou à des clauses contractuelles types. Pour en savoir plus : <a href="https://docs.github.com/site-policy/privacy-policies/github-general-privacy-statement">déclaration de confidentialité de GitHub</a>.</p>
<p>Ces pages n’utilisent aucun cookie, ne chargent ni scripts, ni polices, ni cartes de tiers et n’utilisent aucune mesure d’audience.</p>

<h2>7. Contact par e-mail</h2>
<p>Si tu m’écris, je traite ton adresse e-mail et ton message pour te répondre (art. 6, par. 1, point b) ou f) du RGPD). Je supprime le message une fois l’affaire réglée et en l’absence d’obligation de conservation. Merci de ne pas envoyer de parties ni de données sensibles dont ta demande n’a pas besoin.</p>
<p>La ligne « Envoyer un retour » de l’app ouvre ton logiciel de messagerie avec un message préparé. Il contient la version de l’app, la version d’iOS, le modèle de l’appareil et la langue, afin que je puisse reproduire les problèmes. Tu vois le texte avant de l’envoyer et tu peux le modifier ou le supprimer. L’app n’envoie rien elle-même.</p>

<h2>8. Tes droits</h2>
<p>Le RGPD te donne un droit d’accès (art. 15), de rectification (art. 16), d’effacement (art. 17), de limitation du traitement (art. 18), de portabilité (art. 20) et d’opposition (art. 21). Tu peux retirer à tout moment les autorisations accordées (par exemple appareil photo, notifications, réseau local) dans les Réglages d’iOS. Comme l’app ne conserve aucune donnée sur toi chez l’éditeur, tu peux presque tout consulter et effacer toi-même dans l’app. Je réponds volontiers à tes questions par e-mail.</p>
<p>Tu as aussi le droit d’introduire une réclamation auprès d’une autorité de protection des données, par exemple celle de ton lieu de résidence (en France, la CNIL) ou celle dont relève mon domicile.</p>

<h2>9. Enfants</h2>
<p>L’app ne collecte de données sur personne, enfants compris. En mode enfant, il n’y a ni achats, ni partage, ni liens externes, ni classements, ni jeu en ligne, ni notifications. Il ne se désactive qu’avec la reconnaissance faciale ou le code de l’appareil.</p>

<h2>10. Modifications</h2>
<p>Si l’app change d’une manière qui modifie cette politique, je la mettrai à jour et j’indiquerai la date.</p>
""")

FR["assistance"] = ("Assistance", f"""
<h1>Assistance pour « {APP} »</h1>
<p>Il te manque un jeu ou une règle maison, quelque chose ne fonctionne pas, ou tu as une question ? Écris-moi (en allemand, en anglais ou en français) :</p>
<p><strong><a href="mailto:{{{{MAIL}}}}">{{{{MAIL}}}}</a></strong></p>
<p>Je réponds dès que possible. Pour signaler un problème, il est utile d’indiquer : l’appareil (p. ex. iPhone 15), la version d’iOS, la version de l’app (dans l’app, sous « À propos »), ce que tu as fait et ce qui s’est passé. Merci de ne pas envoyer de parties ni de données personnelles inutiles.</p>

<h2>Questions fréquentes</h2>
<h3>Comment transférer mes parties sur un nouvel appareil ?</h3>
<p>Connecte-toi avec le même identifiant Apple sur tous les appareils et laisse iCloud activé pour Partie dans les Réglages d’iOS. L’app se synchronise alors automatiquement ; il n’y a pas d’interrupteur pour cela dans l’app. Les données se trouvent dans ton iCloud privé, pas chez l’éditeur.</p>
<h3>Comment effacer mes données ?</h3>
<p>Dans « Données », dans les réglages de l’app, tu vois tout et tu peux tout effacer. Supprimer l’app efface toutes les données de l’appareil. Si iCloud était activé pour Partie, supprime aussi l’entrée dans Réglages d’iOS → Identifiant Apple → iCloud → Gérer le stockage.</p>
<h3>L’appareil photo ne lit pas mes dés.</h3>
<p>Pose les dés côte à côte sur une surface unie et bien éclairée. Vérifie dans les Réglages d’iOS que l’app a accès à l’appareil photo. Tu peux aussi saisir les points à la main.</p>
<h3>Le deuxième appareil ne trouve pas l’appareil de jeu.</h3>
<p>Les deux appareils doivent être sur le même réseau Wi-Fi ou proches l’un de l’autre (Bluetooth activé). Autorise l’accès au réseau local pour l’app dans les Réglages d’iOS et saisis le code affiché sur l’appareil de jeu.</p>
<h3>Les classements et les succès manquent.</h3>
<p>Connecte-toi à Game Center dans les Réglages d’iOS. Les classements nécessitent une connexion internet.</p>
<h3>Comment changer la langue ?</h3>
<p>L’app suit la langue que tu choisis pour elle dans les Réglages d’iOS (allemand, anglais, espagnol, français).</p>

<h2>Autres pages</h2>
<p><a href="confidentialite.html">Confidentialité</a> · <a href="../en/legal-notice.html" hreflang="en">Mentions légales (en anglais)</a> · <a href="../en/terms.html" hreflang="en">Conditions d’utilisation (en anglais)</a></p>
""")

# ---------------------------------------------------------------- bauen
def ustid(lang):
    v = (D.get("USTID") or "").strip()
    if not v:
        return ""
    h = "Umsatzsteuer-Identifikationsnummer nach § 27a UStG" if lang == "de" else "VAT ID under § 27a UStG"
    return f"<h2>{h}</h2><p>{html.escape(v)}</p>"


def telefon(lang):
    # Telefon ist freiwillig: leer = Zeile entfällt (Philipp, 30.11.2026: keine Nummer, Kontakt per E-Mail).
    v = (D.get("TELEFON") or "").strip()
    if not v:
        return ""
    return "<br>" + ("Telefon: " if lang == "de" else "Phone: ") + html.escape(v)


INDEX = f"""<!doctype html>
<html lang="de">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{APP}</title><link rel="stylesheet" href="style.css"></head>
<body>
<header><a class="marke" href="index.html">{APP}</a></header>
<main>
<h1>{APP}</h1>
<h2>Deutsch</h2>
<p><a href="de/datenschutz.html">Datenschutz</a> · <a href="de/impressum.html">Impressum</a> · <a href="de/support.html">Support</a> · <a href="de/nutzungsbedingungen.html">Nutzungsbedingungen</a> · <a href="de/kaffee.html">Kaffee-Hinweise</a></p>
<h2>English</h2>
<p><a href="en/privacy.html">Privacy</a> · <a href="en/legal-notice.html">Legal notice</a> · <a href="en/support.html">Support</a> · <a href="en/terms.html">Terms of use</a> · <a href="en/coffee.html">Coffee tip</a></p>
<h2>Español</h2>
<p><a href="es/privacidad.html">Privacidad</a> · <a href="es/soporte.html">Soporte</a></p>
<h2>Français</h2>
<p><a href="fr/confidentialite.html">Confidentialité</a> · <a href="fr/assistance.html">Assistance</a></p>
</main>
</body></html>
"""


def main():
    pruefen = "--pruefen" in sys.argv
    out = {}
    for lang, pages in (("de", DE), ("en", EN), ("es", ES), ("fr", FR)):
        for slug, (titel, body) in pages.items():
            b = body.replace("{{USTID_BLOCK}}", ustid("de")).replace("{{USTID_BLOCK_EN}}", ustid("en"))
            b = b.replace("{{TELEFON_ZEILE}}", telefon("de")).replace("{{TELEFON_ZEILE_EN}}", telefon("en"))
            if lang == "fr":   # geschütztes Leerzeichen vor : ; ! ? und in « » (nur im Text, nicht in HTML-Marken)
                b = re.sub(r"(?<=[^\s<>]) ([:;!?»])(?=[\s<]|$)", "\u00a0\\1", b).replace("« ", "«\u00a0")
                titel = re.sub(r" ([:;!?»])", "\u00a0\\1", titel)
            out[f"{lang}/{slug}.html"] = seite(lang, slug, titel, b)
    out["index.html"] = INDEX
    if pruefen:
        pass
    else:
        for pfad, text in out.items():
            p = HIER / pfad
            p.parent.mkdir(exist_ok=True)
            p.write_text(text, encoding="utf-8")
    offen = sorted(OFFEN - OPTIONAL)
    if offen:
        print("Offene Platzhalter (in daten.json eintragen):", ", ".join(offen))
        print(("Geprüft" if pruefen else f"{len(out)} Seiten geschrieben") + ", NICHT veröffentlichungsreif.")
        sys.exit(1)
    print(("Geprüft" if pruefen else f"{len(out)} Seiten geschrieben") + ", keine offenen Platzhalter.")


if __name__ == "__main__":
    main()
