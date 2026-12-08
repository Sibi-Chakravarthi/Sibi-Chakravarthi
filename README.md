<!--
  Profile README for github.com/Sibi-Chakravarthi/Sibi-Chakravarthi

  Folder layout this README expects (keep the assets folder next to README.md):
    README.md
    itsalister_-avatar-4096.png     (already in your repo)
    assets/header.svg, footer.svg, divider.svg, languages.svg
    assets/cards/*.svg

  Search for YOUR_ and fill in: YOUR_LINKEDIN, YOUR_EMAIL, YOUR_X_HANDLE (or delete those badges).
-->

<p align="center">
  <img src="assets/header.svg" alt="Sibi Chakravarthi: systems programming, game engines, security" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/github/followers/Sibi-Chakravarthi?style=for-the-badge&logo=github&color=7c3aed&labelColor=0d1117" alt="GitHub followers" />
  <img src="https://komarev.com/ghpvc/?username=Sibi-Chakravarthi&style=for-the-badge&color=7c3aed&labelColor=0d1117&label=PROFILE+VIEWS" alt="Profile views" />
  <img src="https://img.shields.io/badge/commits-229-a78bfa?style=for-the-badge&labelColor=0d1117" alt="229 commits" />
  <img src="https://img.shields.io/badge/hackathons-4-67e8f9?style=for-the-badge&labelColor=0d1117" alt="4 hackathons" />
</p>

<p align="center"><img src="assets/divider.svg" alt="" width="70%" /></p>

<img src="itsalister_-avatar-4096.png" align="right" width="170" alt="Sibi's avatar" />

# 👋 Hey, I'm Sibi

I'm a second-year **B.Tech student in AI & Data Science (Quantum Technology)** at **Amrita Vishwa Vidyapeetham, Coimbatore**, originally from **Karur, Tamil Nadu**.

My degree says AI, but my heart says **systems**. I like building things where I can see every layer: a JVM bytecode decompiler in pure-stdlib Python, a raycasting engine with zero game libraries, an offline auditor for research papers.

When I'm not doing that, I'm usually in a hackathon, a half-finished Rust project, or tuning local LLMs on my own hardware.

The long-term plan is to **start my own company**. Everything below is practice for that.

<br clear="right" />

```js
const sibi = {
  pronouns: "he" | "him",
  uni: "Amrita Vishwa Vidyapeetham, Coimbatore",
  degree: "B.Tech AI & Data Science (Quantum Technology), 2nd year",
  code: [Python, Java, JavaScript, Rust /* learning */],
  tools: [Ollama, PyTorch, YOLO, OpenCV, Flask, Git],
  obsessed: ["systems programming", "game engines", "local LLMs", "security"],
  building: "cachebox: a single-binary Rust orchestrator for a Raspberry Pi",
  hackathons: ["Astrava", "Hacktoberfest Hack Day Coimbatore", "Nexora '26", "SIH 2026 (internal)"],
  goal: "start my own company",
};
```

<p align="center"><img src="assets/divider.svg" alt="" width="70%" /></p>

## 🔨 Currently building

**🦀 cachebox**: replacing a pile of Python scripts and systemd services on my Raspberry Pi home media setup with **one compiled Rust binary**: an addon server, background orchestration, a SQLite cache tracker, an embedded dashboard and a `cachebox doctor` diagnostics command.

- [x] Architecture and config design
- [x] Cargo scaffold (`clap`, `serde`, `tracing`)
- [ ] Core services
- [ ] Embedded dashboard
- [ ] `cachebox doctor`

> Early days, and private for now. It's also my excuse to get properly good at Rust.

<p align="center"><img src="assets/divider.svg" alt="" width="70%" /></p>

## 🚀 Featured projects

<p align="center">
  <a href="https://github.com/Sibi-Chakravarthi/JavaDecompiler"><img src="assets/cards/neurodecomp.svg" alt="NeuroDecomp" width="49%" /></a>
  <a href="https://github.com/Sibi-Chakravarthi/RayForge-Engine"><img src="assets/cards/rayforge.svg" alt="RayForge Engine" width="49%" /></a>
  <a href="https://github.com/KrishivSIyer/deskreject-gaurd"><img src="assets/cards/deskreject.svg" alt="deskreject-gaurd" width="49%" /></a>
  <a href="https://github.com/Sibi-Chakravarthi/Agro-Vision"><img src="assets/cards/agrovision.svg" alt="Agro-Vision" width="49%" /></a>
  <img src="assets/cards/ugv-rover.svg" alt="UGV Fire Rover" width="49%" />
</p>

| Project | What I built | Status |
| --- | --- | --- |
| **[NeuroDecomp](https://github.com/Sibi-Chakravarthi/JavaDecompiler)** | Almost all of it: the `.class`/`.jar` parser, disassembler, CFG builder, symbolic stack lifter, local-LLM semantic restorer, 3-layer security auditor (30+ CWEs, SARIF export) and the 3-pane web UI | v0.3.0, ~52 days of work |
| **[RayForge Engine](https://github.com/Sibi-Chakravarthi/RayForge-Engine)** | The whole engine: raycaster, renderer, game loop, A* enemies, weapons and items, plus the Python map generator | Playable, multi-wave |
| **[deskreject-gaurd](https://github.com/KrishivSIyer/deskreject-gaurd)** | PDF ingestion and layout engine, pipeline and risk scoring, synthetic benchmark and eval harness, tests, Streamlit UI fixes (team of 4) | Working MVP, MIT licensed |
| **[Agro-Vision](https://github.com/Sibi-Chakravarthi/Agro-Vision)** | Dataset prep, augmentation and the YOLOv11s training pipeline, plus the early UI and map features (team of 4) | Working MVP |
| **UGV Fire Rover** | Solo: Pi-side camera streamer, UDP motor listener with a deadman stop, and the laptop-side YOLO "brain" | Working, private |

<p align="center"><img src="assets/divider.svg" alt="" width="70%" /></p>

## 🏆 Hackathons and team builds

| Event | What we built | My part |
| --- | --- | --- |
| **Astrava Hackathon** | [Agro-Vision](https://github.com/Sibi-Chakravarthi/Agro-Vision), crop disease detection with a voice bot | Training pipeline and early UI |
| **Hacktoberfest Hack Day Coimbatore** (Init Club × IDEA Club) | [deskreject-gaurd](https://github.com/KrishivSIyer/deskreject-gaurd), an offline paper auditor | Core ingestion, scoring and the eval harness |
| **Nexora '26** | Crop Disaster Alerting System, an Agro-Vision successor with a fungicide recommender, Tamil voice output and a WhatsApp bot | Unified the Flask app, built the fungicide lookup and the EfficientNet-B0 scripts |
| **Smart India Hackathon 2026** (Amrita internal round) | Submissions for two problem statements: crop disease and pest management, and AI-driven cataloging for artisans | Team leader of **Team Tomato Chutney** |

<p align="center"><img src="assets/divider.svg" alt="" width="70%" /></p>

## 📊 By the numbers

<!-- Activity chart removed until it is regenerated without the archived project -->

<p align="center">
  <img src="assets/languages.svg" alt="Approximate lines of code per language" width="100%" />
</p>

<p align="center"><img src="assets/divider.svg" alt="" width="70%" /></p>

## 🧰 Toolbox

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Java-ED8B00?style=for-the-badge&logo=openjdk&logoColor=white" alt="Java" />
  <img src="https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black" alt="JavaScript" />
  <img src="https://img.shields.io/badge/Rust-000000?style=for-the-badge&logo=rust&logoColor=white" alt="Rust (learning)" />
  <img src="https://img.shields.io/badge/Bash-4EAA25?style=for-the-badge&logo=gnubash&logoColor=white" alt="Bash" />
  <br />
  <img src="https://img.shields.io/badge/PyTorch-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white" alt="PyTorch" />
  <img src="https://img.shields.io/badge/YOLO-111F68?style=for-the-badge" alt="YOLO" />
  <img src="https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" alt="OpenCV" />
  <img src="https://img.shields.io/badge/Ollama-000000?style=for-the-badge&logo=ollama&logoColor=white" alt="Ollama" />
  <img src="https://img.shields.io/badge/ChromaDB-FF6446?style=for-the-badge" alt="ChromaDB" />
  <br />
  <img src="https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask" />
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit" />
  <br />
  <img src="https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white" alt="Git" />
  <img src="https://img.shields.io/badge/GitHub_Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white" alt="GitHub Actions" />
  <img src="https://img.shields.io/badge/Raspberry_Pi-A22846?style=for-the-badge&logo=raspberrypi&logoColor=white" alt="Raspberry Pi" />
</p>

<p align="center"><img src="assets/divider.svg" alt="" width="70%" /></p>

## 📈 GitHub stats

<p align="center">
  <img src="https://github-readme-stats.vercel.app/api?username=Sibi-Chakravarthi&show_icons=true&hide_border=true&bg_color=0d1117&title_color=a78bfa&text_color=c9d1d9&icon_color=67e8f9" alt="GitHub stats" height="170" />
  <img src="https://streak-stats.demolab.com/?user=Sibi-Chakravarthi&hide_border=true&background=0D1117&ring=A78BFA&fire=F472B6&currStreakLabel=A78BFA&sideLabels=C9D1D9&currStreakNum=C9D1D9&sideNums=C9D1D9&dates=8B949E" alt="GitHub streak" height="170" />
</p>

<sub>These two cards only count public activity. The language chart above comes from a local audit of my repos, private ones included.</sub>

<p align="center"><img src="assets/divider.svg" alt="" width="70%" /></p>

## 🤝 Let's connect

I like meeting people who build weird, low-level, ambitious things, so if you want to team up on a hackathon, talk Rust, or argue about bytecode, say hi.

<p align="center">
  <a href="https://www.linkedin.com/in/YOUR_LINKEDIN"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn" /></a>
  <a href="mailto:YOUR_EMAIL"><img src="https://img.shields.io/badge/Email-EA4335?style=for-the-badge&logo=gmail&logoColor=white" alt="Email" /></a>
  <a href="https://x.com/YOUR_X_HANDLE"><img src="https://img.shields.io/badge/X-000000?style=for-the-badge&logo=x&logoColor=white" alt="X" /></a>
</p>

```text
         _ __    _
   _____(_) /_  (_)
  / ___/ / __ \/ /
 (__  ) / /_/ / /
/____/_/_.___/_/
```

<p align="center">
  <img src="assets/footer.svg" alt="while (alive) { build(); break(); learn(); }" width="100%" />
</p>
