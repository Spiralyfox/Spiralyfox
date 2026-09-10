<!-- Bannière -->
```mermaid
sequenceDiagram
    autonumber
    participant Cmd as Commande
    participant FXS as FormationXmlSync
    participant SXS as SuiviXmlSync
    participant XML as XML disque
    participant Fdb as formations
    participant PTS as Svc parcours
    participant Pdb as parcours + stats

    Note over Cmd,Pdb: PHASE 1 - sync:formations
    Cmd->>FXS: run('f' / 'hf' / 'c')
    FXS->>XML: lit + parse les sessions
    loop chaque session
        FXS->>Fdb: crée / met à jour la formation
    end
    FXS->>Fdb: archive les formations non vues
    FXS-->>Cmd: bilan formations

    Note over Cmd,Pdb: PHASE 2 - sync:suivi
    Cmd->>SXS: run('f' / 'hf' / 'c')
    SXS->>XML: lit + parse les sessions
    SXS->>Fdb: résout chaque session -> formation
    SXS->>SXS: construit events[formation][agent]
    SXS->>PTS: reconcile(events, type)
    PTS->>Pdb: 3 lectures, diff mémoire, écritures par lots
    PTS-->>SXS: compteurs
    SXS-->>Cmd: bilan parcours
```

<p align="center">
  <img src="https://i.postimg.cc/sf5H5m11/Enkeli-Neptune-Trip.jpg">
</p>

<h1 align="center">Spiralyfox</h1>
<p align="center">
  Developer • Creative Builder
</p>

---

## À propos

Je développe des projets techniques et créatifs en partant de zéro.  
Mon objectif n’est pas seulement de faire fonctionner quelque chose, mais de comprendre en profondeur comment ça marche et de construire des systèmes propres, optimisés et évolutifs.

Je travaille principalement sur des projets liés au développement web, des applications pour mon utilisation personnelle et à l’automatisation.  
Je m’intéresse aussi à la production musicale et aux expérimentations autour du son et du numérique.

---

## Stack & Technologies

Langages maîtrisés : Java, Python, C#, HTML, CSS, JavaScript, php, SkriptMC
<br>
Environnements : XAMPP, Apache, MySQL
<br>
Outils : Git, GitHub, VS Code, Antigravity, Suite Jetbrains, VirtualBox
<br>
Systèmes : Windows Server / Hébergement local / Linux
<br>

---

## Statistiques GitHub

<div align="center">

<!-- ─── Badges ───────────────────────────────────────────── -->
<img src="https://img.shields.io/github/followers/Spiralyfox?style=for-the-badge&color=bb9af7" />
<img src="https://img.shields.io/github/stars/Spiralyfox?affiliations=OWNER&style=for-the-badge&color=f7768e" />

<br><br>

<table>
<tr>
<td align="center">
<b>Activity</b><br>
<img src="https://streak-stats.demolab.com?user=Spiralyfox&hide_border=true&background=1a1b27&ring=f7768e&fire=f7768e&currStreakLabel=7aa2f7&sideLabels=a9b1d6&dates=a9b1d6&currStreakNum=f7768e&sideNums=bb9af7&border_radius=12" />
</td>

<td align="center">
<b>Languages</b><br>
<img src="https://github-readme-stats-fast.vercel.app/api/top-langs/?username=spiralyfox&layout=compact&theme=tokyonight" />
</td>
</tr>
</table>

<br><br>

<!-- ─── Activity Graph ───────────────────────────────────── -->
<img width="100%" src="https://github-readme-activity-graph.vercel.app/graph?username=Spiralyfox&bg_color=1a1b27&color=7aa2f7&line=bb9af7&point=f7768e&area=true&hide_border=true" />

</div>

---

## Contact

Linkedin : [Linkedin de Mattéo DAURIAC](https://www.linkedin.com/in/matt%C3%A9o-dauriac-31264334b/)
<br>
Réseaux : @Spiralyfox
<br>
GitHub : https://github.com/Spiralyfox

<!-- Bannière -->
<p align="center">
  <img src="https://i.postimg.cc/PJn6Bp3B/Enkeli-Neptune-Glitch.jpg" alt="Banner" width="100%">
</p>
