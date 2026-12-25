# Websites für lokale Betriebe

- Neue Seiten (Bäckerei, Eisdiele, Burgerladen, Friseur usw.) mit dem Skill `hallmark` bauen (`.claude/skills/hallmark`, MIT, von github.com/Nutlope/hallmark, Commit 04977e1).
- Bestehende Seiten nur damit umbauen, wenn ausdrücklich danach gefragt wird.
- Statt `sloplint.mjs --render` das Skript `tools/hallmark-check.sh <datei> --genre <genre>` nehmen. Es richtet den Browser auch in Cloud-Sessions ein.
- Öffnungszeiten, Preise, Adressen und Bewertungen nie erfinden. Beispielinhalte sichtbar als Platzhalter kennzeichnen.
- Zusätzlich eingebaut, `hallmark` bleibt der Standard:
  - `design-taste-frontend` und `taste-copywriting` (MIT, github.com/Leonxlnx/taste-skill, Commit bada7b7, kompakte Fassung aus `tools/pack.mjs`, ohne Hook). Browser-Check mit `tools/taste-check.sh` statt `look.mjs`.
  - `gsap-*` (MIT, github.com/greensock/gsap-skills, Commit aed9cfd) für Animationen.
  - `tools/bausteine` mit GSAP und den kostenlosen 3D-Komponenten von ThreeUI, siehe README dort.
