---
download: true
exportFilename: slides
export:
  waitUntil: load
  wait: 1000
  timeout: 120000
addons:
  - "../"
defaults:
  layout: bonn-content
layout: bonn-cover
subhead: Paper Analysis
home: ../../
---

# Paper Analysis

## Current research in geospatial representation learning

Three sessions, four papers per session, author teams of five, and a simulated peer review

<!--
Overview deck for the Paper Analysis phase of the GRL course.
Papers are assigned one week ahead: read from Nov 27, Dec 4, Dec 11; present on Dec 4, Dec 11, Dec 18 (lab slot, 13:00–15:00).
-->

---

# Peer Review in Machine Learning

Conferences such as **NeurIPS, ICML, ICLR, CVPR, and ECCV** decide on papers in a multi-stage review.

<svg viewBox="0 0 960 330" class="w-full mt-4" font-family="inherit">
<defs>
<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#64748b"/></marker>
</defs>
<!-- simulated part -->
<rect x="3" y="6" width="530" height="314" rx="14" fill="none" stroke="#0369a1" stroke-width="2" stroke-dasharray="8 5"/>
<text x="18" y="30" style="font-size:14px" font-weight="700" fill="#0369a1">Simulated in this phase</text>
<!-- author-reviewer exchanges -->
<g stroke="#64748b" stroke-width="1.6" fill="none">
<path d="M190,150 C250,150 260,55 330,55" marker-end="url(#ah)" marker-start="url(#ah)"/>
<path d="M190,165 L330,165" marker-end="url(#ah)" marker-start="url(#ah)"/>
<path d="M190,180 C250,180 260,275 330,275" marker-end="url(#ah)" marker-start="url(#ah)"/>
<!-- reviews to meta-reviewer -->
<path d="M520,55 C590,55 590,150 640,150" marker-end="url(#ah)"/>
<path d="M520,165 L640,165" marker-end="url(#ah)"/>
<path d="M520,275 C590,275 590,180 640,180" marker-end="url(#ah)"/>
<path d="M800,165 L838,165" marker-end="url(#ah)"/>
</g>
<!-- reviewer discussion -->
<path d="M425,85 L425,135 M425,195 L425,245" stroke="#d97706" stroke-width="1.6" stroke-dasharray="5 4" fill="none"/>
<text x="433" y="114" style="font-size:12px" fill="#92400e">discussion</text>
<text x="433" y="224" style="font-size:12px" fill="#92400e">discussion</text>
<!-- edge labels -->
<text x="255" y="157" style="font-size:12px" fill="#475569" text-anchor="middle">review ⇄ rebuttal</text>
<text x="580" y="157" style="font-size:12px" fill="#475569" text-anchor="middle">scores</text>
<!-- paper / authors -->
<rect x="10" y="115" width="180" height="100" rx="10" fill="#f0f9ff" stroke="#38bdf8"/>
<text x="100" y="150" style="font-size:17px" font-weight="600" text-anchor="middle" fill="#0c4a6e">Paper</text>
<text x="100" y="172" style="font-size:13px" text-anchor="middle" fill="#0c4a6e">Authors submit,</text>
<text x="100" y="190" style="font-size:13px" text-anchor="middle" fill="#0c4a6e">then write a rebuttal</text>
<!-- reviewers -->
<g style="font-size:13px" fill="#78350f">
<rect x="330" y="25" width="190" height="60" rx="10" fill="#fffbeb" stroke="#fbbf24"/>
<text x="425" y="50" style="font-size:16px" font-weight="600" text-anchor="middle">Reviewer 1</text>
<text x="425" y="70" text-anchor="middle">reject … borderline … accept</text>
<rect x="330" y="135" width="190" height="60" rx="10" fill="#fffbeb" stroke="#fbbf24"/>
<text x="425" y="160" style="font-size:16px" font-weight="600" text-anchor="middle">Reviewer 2</text>
<text x="425" y="180" text-anchor="middle">reject … borderline … accept</text>
<rect x="330" y="245" width="190" height="60" rx="10" fill="#fffbeb" stroke="#fbbf24"/>
<text x="425" y="270" style="font-size:16px" font-weight="600" text-anchor="middle">Reviewer 3</text>
<text x="425" y="290" text-anchor="middle">reject … borderline … accept</text>
</g>
<!-- meta-reviewer -->
<rect x="640" y="115" width="160" height="100" rx="10" fill="#f8fafc" stroke="#94a3b8"/>
<text x="720" y="150" style="font-size:16px" font-weight="600" text-anchor="middle" fill="#1e293b">Meta-reviewer</text>
<text x="720" y="170" style="font-size:13px" text-anchor="middle" fill="#334155">(area chair)</text>
<text x="720" y="192" style="font-size:13px" text-anchor="middle" fill="#334155">recommends</text>
<!-- decision -->
<rect x="840" y="125" width="112" height="80" rx="10" fill="#f8fafc" stroke="#94a3b8"/>
<text x="896" y="155" style="font-size:15px" font-weight="600" text-anchor="middle" fill="#1e293b">Decision</text>
<text x="896" y="174" style="font-size:12px" text-anchor="middle" fill="#334155">senior area</text>
<text x="896" y="190" style="font-size:12px" text-anchor="middle" fill="#334155">chairs</text>
</svg>

At ICLR, and for accepted NeurIPS papers, the reviews and rebuttals are public on **OpenReview**. In our sessions, you play the **rebuttal** (authors) and the **discussion** (reviewers) live.

---

# Author Roleplay: A Simulated Peer Review

<div class="grid grid-cols-[1.25fr_0.75fr] gap-7 mt-2 items-start">

<div>

Each paper has an **author team of five** that creates the slides for its paper **together**. The other teams are its **reviewers**.

<div class="grid grid-cols-5 gap-2 mt-4 mb-5 text-xs">

<div class="p-1.5 rounded-lg border border-sky-400 bg-sky-50 text-sky-950">
<div class="text-center uppercase opacity-75 font-semibold">First author</div>
<div class="i-carbon:user-avatar-filled-alt mx-auto mt-1 text-3xl opacity-75"></div>
</div>

<div class="p-1.5 rounded-lg border border-sky-400 bg-sky-50 text-sky-950">
<div class="text-center uppercase opacity-75 font-semibold">First author</div>
<div class="i-carbon:user-avatar-filled-alt mx-auto mt-1 text-3xl opacity-75"></div>
</div>

<div class="p-1.5 rounded-lg border border-amber-400 bg-amber-50 text-amber-950">
<div class="text-center uppercase opacity-75 font-semibold">Last author</div>
<div class="i-carbon:user-avatar-filled-alt mx-auto mt-1 text-3xl opacity-75"></div>
</div>

<div class="p-1.5 rounded-lg border border-amber-400 bg-amber-50 text-amber-950">
<div class="text-center uppercase opacity-75 font-semibold">Last author</div>
<div class="i-carbon:user-avatar-filled-alt mx-auto mt-1 text-3xl opacity-75"></div>
</div>

<div class="p-1.5 rounded-lg border border-amber-400 bg-amber-50 text-amber-950">
<div class="text-center uppercase opacity-75 font-semibold">Last author</div>
<div class="i-carbon:user-avatar-filled-alt mx-auto mt-1 text-3xl opacity-75"></div>
</div>

</div>

- **First authors** know the paper **in depth** (methods and experiments), present it, and defend it against the reviewers
- **Last authors** know the paper **in overview** (introduction and related work), help defend it, and review one other paper with critical questions

</div>

<div>

<img src="./figures/paper.jpg" class="w-full max-h-[420px] object-contain rounded-lg border shadow-sm" />

</div>

</div>

---

# Your Role as First Author

**You own the paper.**

### Prepare

- Know your paper **in depth**, focusing on the **methods and experiments**: how it works and why
- Create the slides **together with the last authors** of your team, and present them
- Anticipate critical questions

### In the session

- **Defend the paper** with arguments and evidence from the paper
- Admitting a limitation is fine. Explain why it matters or why it does not

<div class="mt-6 p-3 rounded-lg border border-sky-400 bg-sky-50 text-sky-950">

Every first author takes part in the defense. Be ready to answer questions on **any part** of the paper.

</div>

---

# Your Role as Last Author

**You know the context, and you review.**

### Prepare

- Know your own paper **in overview**, focusing on the **introduction and related work**: where it sits in the field
- Create the slides **together with the first authors** of your team
- Read the paper you review until you understand it, then prepare critical questions

### In the session

- **Review:** ask critical questions about strengths, limitations, and weaknesses
- **Support:** help defend your own paper

<div class="mt-4 p-3 rounded-lg border border-amber-400 bg-amber-50 text-amber-950">

**Ask critical questions, not understanding questions:** probe a specific choice, assumption, or claim.<br>
“Why only evaluate on X? Would it work on Y?”, not “Can you explain the method again?”

</div>

<div class="mt-3">

**Tip:** Study the OpenReview discussions, with the reviewers’ comments and the authors’ responses. They are linked on the session slides.

</div>

---

# Three Paper Analysis Sessions

| Session | Read | Present | Topic | Focus |
| --- | --- | --- | --- | --- |
| **1** | from Nov 27 | **Dec 4** | Location Encoders and INRs | Encoding coordinates on the sphere, spherical harmonics, neural fields over the globe |
| **2** | from Dec 4 | **Dec 11** | Implicit Earth Embeddings | Location encoders pre-trained by contrastive alignment with images: embeddings you query by coordinates |
| **3** | from Dec 11 | **Dec 18** | Explicit Earth Embeddings | Geospatial foundation models that turn observations into embeddings: embeddings you compute from data |

**Progression:** how to encode a location → learning *what is at* a location → learning *from what we observe* there

---

# Look Up Your Paper Assignments

Find your **paper**, your **role** (first or last author), and the **paper you review** for each session.

- Everyone serves as **both first and last author** across the three sessions
- Each session: **four papers**, each with **two first and three last authors**
- You keep the **same team** for all sessions; **roles rotate** each session
- Each paper is reviewed by one last author from **each of the three other teams**
- If you cannot attend a session, you are a last author that day with no review task

<div class="flex justify-center mt-8">

<a href="https://ecampus.uni-bonn.de/go/file/4363794/download" target="_blank" class="flex items-center gap-4 px-8 py-5 rounded-xl border-2 !border-solid border-amber-400 bg-amber-50 text-amber-950 no-underline hover:bg-amber-100 shadow-sm">
<div class="i-carbon:document-pdf text-5xl shrink-0"></div>
<div><div class="text-2xl font-semibold">Paper assignments</div><div class="text-base mt-1">PDF on eCampus (login required)</div></div>
</a>

</div>

---

# Paper Analysis Session Timeline

Sessions take place in the lab slot, **13:00–15:00**, Seminarraum 2.003.

| Time | Activity |
| --- | --- |
| **13:00–13:05** | Topic framing |
| **13:05–13:30** | Paper 1: presentation (10 min), review and defense (15 min) |
| **13:30–13:55** | Paper 2: presentation (10 min), review and defense (15 min) |
| **13:55–14:20** | Paper 3: presentation (10 min), review and defense (15 min) |
| **14:20–14:45** | Paper 4: presentation (10 min), review and defense (15 min) |
| **14:45–15:00** | Synthesis across the four papers |

---

# Session 1: Location Encoders and INRs

**Read from November 27 · Present December 4**

*How should a machine-learning model represent a location on Earth?*

<div class="flex flex-col gap-1.5 mt-2">

<div class="flex gap-3 items-start px-3 py-1.5 rounded-lg border border-slate-200 bg-slate-50">
<div class="shrink-0 w-7 h-7 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold text-sm">1</div>
<div class="min-w-0 leading-snug text-[0.85rem]">
<div><strong>Sphere2Vec:</strong> <a href="https://arxiv.org/abs/2306.17624" target="_blank">Sphere2Vec: A General-Purpose Location Representation Learning over a Spherical Surface for Large-Scale Geospatial Predictions</a></div>
<div class="text-xs mt-0.5 opacity-85">Mai, Xuan, Zuo, He et al. <em>ISPRS J. Photogramm. Remote Sens.</em> 2023 · <a href="https://openreview.net/forum?id=FS0XKbpkdOu" target="_blank">OpenReview (ICLR 2022)</a> · <a href="https://docs.google.com/presentation/d/1rBrZIs7N-wG-NiPvUVZ8oHcs5pxp6E6OE57ssX_rF-k/edit" target="_blank"><strong>Team slides</strong></a></div>
</div>
<a href="https://arxiv.org/abs/2306.17624" target="_blank" class="shrink-0 ml-auto !border-0"><img src="./figures/papers/s1p1-sphere2vec.png" alt="First page of the paper" class="h-[3rem] w-auto rounded-sm border border-slate-300 bg-white shadow-sm" /></a>
</div>

<div class="flex gap-3 items-start px-3 py-1.5 rounded-lg border border-slate-200 bg-slate-50">
<div class="shrink-0 w-7 h-7 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold text-sm">2</div>
<div class="min-w-0 leading-snug text-[0.85rem]">
<div><strong>Spherical Harmonics and SIREN:</strong> <a href="https://proceedings.iclr.cc/paper_files/paper/2024/hash/073c8584ef86bee26fe9d639ec648e28-Abstract-Conference.html" target="_blank">Geographic Location Encoding with Spherical Harmonics and Sinusoidal Representation Networks</a></div>
<div class="text-xs mt-0.5 opacity-85">Rußwurm, Klemmer, Rolf, Zbinden, Tuia. <em>ICLR 2024</em> · <a href="https://openreview.net/forum?id=PudduufFLa" target="_blank">OpenReview</a> · <a href="https://docs.google.com/presentation/d/1JjE6S-gJwhP3kjrpopHbiDrtwP6serknjt88dRxcCwg/edit" target="_blank"><strong>Team slides</strong></a></div>
</div>
<a href="https://proceedings.iclr.cc/paper_files/paper/2024/hash/073c8584ef86bee26fe9d639ec648e28-Abstract-Conference.html" target="_blank" class="shrink-0 ml-auto !border-0"><img src="./figures/papers/s1p2-sh-siren.png" alt="First page of the paper" class="h-[3rem] w-auto rounded-sm border border-slate-300 bg-white shadow-sm" /></a>
</div>

<div class="flex gap-3 items-start px-3 py-1.5 rounded-lg border border-slate-200 bg-slate-50">
<div class="shrink-0 w-7 h-7 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold text-sm">3</div>
<div class="min-w-0 leading-snug text-[0.85rem]">
<div><strong>Spatial INR:</strong> <a href="https://proceedings.mlr.press/v202/cole23a.html" target="_blank">Spatial Implicit Neural Representations for Global-Scale Species Mapping</a></div>
<div class="text-xs mt-0.5 opacity-85">Cole, Van Horn, Lange, Shepard et al. <em>ICML 2023</em> · <a href="https://openreview.net/forum?id=C6IDiP5Or9" target="_blank">OpenReview</a> · <a href="https://docs.google.com/presentation/d/1X3S76md3QNBDZ5NttFmhigJs2tz3_Kqm1xARwsOmhu0/edit" target="_blank"><strong>Team slides</strong></a></div>
</div>
<a href="https://proceedings.mlr.press/v202/cole23a.html" target="_blank" class="shrink-0 ml-auto !border-0"><img src="./figures/papers/s1p3-sinr.png" alt="First page of the paper" class="h-[3rem] w-auto rounded-sm border border-slate-300 bg-white shadow-sm" /></a>
</div>

<div class="flex gap-3 items-start px-3 py-1.5 rounded-lg border border-slate-200 bg-slate-50">
<div class="shrink-0 w-7 h-7 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold text-sm">4</div>
<div class="min-w-0 leading-snug text-[0.85rem]">
<div><strong>Slepian Functions:</strong> <a href="https://openreview.net/forum?id=eWQQ0tO0kB" target="_blank">Localized, High-resolution Geographic Representations with Slepian Functions</a></div>
<div class="text-xs mt-0.5 opacity-85">Rao, Crasto, Ooms, Rolnick, Klemmer, Rußwurm. <em>ICML 2026</em> · <a href="https://openreview.net/forum?id=eWQQ0tO0kB" target="_blank">OpenReview</a> · <a href="https://arxiv.org/abs/2602.00392" target="_blank">arXiv</a> · <a href="https://docs.google.com/presentation/d/1X99zpAqKA5jJzU-3mND5AcMf4QaGley8Uojq0qYlg7s/edit" target="_blank"><strong>Team slides</strong></a></div>
</div>
<a href="https://openreview.net/forum?id=eWQQ0tO0kB" target="_blank" class="shrink-0 ml-auto !border-0"><img src="./figures/papers/s1p4-slepian.png" alt="First page of the paper" class="h-[3rem] w-auto rounded-sm border border-slate-300 bg-white shadow-sm" /></a>
</div>

</div>

**Synthesis:** How should the sphere enter the model: through the encoding, the basis functions, or the network?

---

# Session 2: Implicit Earth Embeddings

**Read from December 4 · Present December 11**

*Can a location encoder learn what is at a place, so that coordinates alone become a useful embedding?*

<div class="flex flex-col gap-1.5 mt-2">

<div class="flex gap-3 items-start px-3 py-1.5 rounded-lg border border-slate-200 bg-slate-50">
<div class="shrink-0 w-7 h-7 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold text-sm">1</div>
<div class="min-w-0 leading-snug text-[0.85rem]">
<div><strong>GeoCLIP:</strong> <a href="https://proceedings.neurips.cc/paper_files/paper/2023/hash/1b57aaddf85ab01a2445a79c9edc1f4b-Abstract-Conference.html" target="_blank">GeoCLIP: Clip-Inspired Alignment between Locations and Images for Effective Worldwide Geo-localization</a></div>
<div class="text-xs mt-0.5 opacity-85">Vivanco Cepeda, Nayak, Shah. <em>NeurIPS 2023</em> · <a href="https://openreview.net/forum?id=I18BXotQ7j" target="_blank">OpenReview</a> · <a href="https://docs.google.com/presentation/d/1yVfmgpWnce2Jk8uXuYHa2Ba7LyEwk9OEwihFVZ2pesA/edit" target="_blank"><strong>Team slides</strong></a></div>
</div>
<a href="https://proceedings.neurips.cc/paper_files/paper/2023/hash/1b57aaddf85ab01a2445a79c9edc1f4b-Abstract-Conference.html" target="_blank" class="shrink-0 ml-auto !border-0"><img src="./figures/papers/s2p1-geoclip.png" alt="First page of the paper" class="h-[3rem] w-auto rounded-sm border border-slate-300 bg-white shadow-sm" /></a>
</div>

<div class="flex gap-3 items-start px-3 py-1.5 rounded-lg border border-slate-200 bg-slate-50">
<div class="shrink-0 w-7 h-7 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold text-sm">2</div>
<div class="min-w-0 leading-snug text-[0.85rem]">
<div><strong>SatCLIP:</strong> <a href="https://ojs.aaai.org/index.php/AAAI/article/view/32457" target="_blank">SatCLIP: Global, General-Purpose Location Embeddings with Satellite Imagery</a></div>
<div class="text-xs mt-0.5 opacity-85">Klemmer, Rolf, Robinson, Mackey, Rußwurm. <em>AAAI 2025</em> · <a href="https://openreview.net/forum?id=8fKaSNB0nX" target="_blank">OpenReview (workshop version)</a> · <a href="https://docs.google.com/presentation/d/15M25e9r5joA2nQzY5zXRAdDZ0DRySITyzRjiRaackAM/edit" target="_blank"><strong>Team slides</strong></a></div>
</div>
<a href="https://ojs.aaai.org/index.php/AAAI/article/view/32457" target="_blank" class="shrink-0 ml-auto !border-0"><img src="./figures/papers/s2p2-satclip.png" alt="First page of the paper" class="h-[3rem] w-auto rounded-sm border border-slate-300 bg-white shadow-sm" /></a>
</div>

<div class="flex gap-3 items-start px-3 py-1.5 rounded-lg border border-slate-200 bg-slate-50">
<div class="shrink-0 w-7 h-7 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold text-sm">3</div>
<div class="min-w-0 leading-snug text-[0.85rem]">
<div><strong>TTE:</strong> <a href="https://arxiv.org/abs/2606.27514" target="_blank">Tessellating The Earth</a></div>
<div class="text-xs mt-0.5 opacity-85">Cher, Iqbal, Xing, Wei, Jacobs. <em>ECCV 2026</em> · <a href="https://docs.google.com/presentation/d/1VjG_IeBf0dljEU1XReVJ6VGHviB0o6_iCDBklYo6FX8/edit" target="_blank"><strong>Team slides</strong></a></div>
</div>
<a href="https://arxiv.org/abs/2606.27514" target="_blank" class="shrink-0 ml-auto !border-0"><img src="./figures/papers/s2p3-tte.png" alt="First page of the paper" class="h-[3rem] w-auto rounded-sm border border-slate-300 bg-white shadow-sm" /></a>
</div>

<div class="flex gap-3 items-start px-3 py-1.5 rounded-lg border border-slate-200 bg-slate-50">
<div class="shrink-0 w-7 h-7 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold text-sm">4</div>
<div class="min-w-0 leading-snug text-[0.85rem]">
<div><strong>Chronosphere:</strong> <a href="https://arxiv.org/abs/2609.21872" target="_blank">Chronosphere: Space-Time Tessellation of Local Climate Experts</a></div>
<div class="text-xs mt-0.5 opacity-85">Cher, Xing, Li, Wei, Corley, Jacobs. <em>arXiv 2026</em> · <a href="https://docs.google.com/presentation/d/1IwAYCY_7jRwMW2mxGxqEN8OPVdDkbbZFRUhcPpZeOE4/edit" target="_blank"><strong>Team slides</strong></a></div>
</div>
<a href="https://arxiv.org/abs/2609.21872" target="_blank" class="shrink-0 ml-auto !border-0"><img src="./figures/papers/s2p4-chronosphere.png" alt="First page of the paper" class="h-[3rem] w-auto rounded-sm border border-slate-300 bg-white shadow-sm" /></a>
</div>

</div>

**Synthesis:** What does the paired modality teach the location encoder, and what does it miss?

---

# Session 3: Explicit Earth Embeddings

**Read from December 11 · Present December 18**

*How do geospatial foundation models turn satellite observations into reusable embeddings?*

<div class="flex flex-col gap-1.5 mt-2">

<div class="flex gap-3 items-start px-3 py-1.5 rounded-lg border border-slate-200 bg-slate-50">
<div class="shrink-0 w-7 h-7 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold text-sm">1</div>
<div class="min-w-0 leading-snug text-[0.85rem]">
<div><strong>Galileo:</strong> <a href="https://proceedings.mlr.press/v267/tseng25a.html" target="_blank">Galileo: Learning Global & Local Features of Many Remote Sensing Modalities</a></div>
<div class="text-xs mt-0.5 opacity-85">Tseng, Fuller, Reil, Herzog et al. <em>ICML 2025</em> · <a href="https://openreview.net/forum?id=gqZO3eSZRy" target="_blank">OpenReview</a> · <a href="https://docs.google.com/presentation/d/1RKqMxKBMWyjUFN6aoo7dnEKGiBdqyeb1m03nSvx1Lbw/edit" target="_blank"><strong>Team slides</strong></a></div>
</div>
<a href="https://proceedings.mlr.press/v267/tseng25a.html" target="_blank" class="shrink-0 ml-auto !border-0"><img src="./figures/papers/s3p1-galileo.png" alt="First page of the paper" class="h-[3rem] w-auto rounded-sm border border-slate-300 bg-white shadow-sm" /></a>
</div>

<div class="flex gap-3 items-start px-3 py-1.5 rounded-lg border border-slate-200 bg-slate-50">
<div class="shrink-0 w-7 h-7 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold text-sm">2</div>
<div class="min-w-0 leading-snug text-[0.85rem]">
<div><strong>TESSERA:</strong> <a href="https://openaccess.thecvf.com/content/CVPR2026/papers/Feng_TESSERA_Temporal_Embeddings_of_Surface_Spectra_for_Earth_Representation_and_CVPR_2026_paper.pdf" target="_blank">TESSERA: Temporal Embeddings of Surface Spectra for Earth Representation and Analysis</a></div>
<div class="text-xs mt-0.5 opacity-85">Feng, Atzberger, Jaffer, Knezevic et al. <em>CVPR 2026</em> · <a href="https://openreview.net/forum?id=hu1mqEnbmU" target="_blank">OpenReview</a> · <a href="https://docs.google.com/presentation/d/1PsxPccOBEonr0M9rnuThNhSNlSLUBpyTk3aCmMQcwqk/edit" target="_blank"><strong>Team slides</strong></a></div>
</div>
<a href="https://openaccess.thecvf.com/content/CVPR2026/papers/Feng_TESSERA_Temporal_Embeddings_of_Surface_Spectra_for_Earth_Representation_and_CVPR_2026_paper.pdf" target="_blank" class="shrink-0 ml-auto !border-0"><img src="./figures/papers/s3p2-tessera.png" alt="First page of the paper" class="h-[3rem] w-auto rounded-sm border border-slate-300 bg-white shadow-sm" /></a>
</div>

<div class="flex gap-3 items-start px-3 py-1.5 rounded-lg border border-slate-200 bg-slate-50">
<div class="shrink-0 w-7 h-7 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold text-sm">3</div>
<div class="min-w-0 leading-snug text-[0.85rem]">
<div><strong>Intrinsic Dimension:</strong> <a href="https://arxiv.org/abs/2511.02101" target="_blank">Measuring the Intrinsic Dimension of Earth Representations</a></div>
<div class="text-xs mt-0.5 opacity-85">Rao, Rußwurm, Klemmer, Rolf. <em>ICLR 2026</em> · <a href="https://openreview.net/forum?id=gQPD83DrGp" target="_blank">OpenReview</a> · <a href="https://docs.google.com/presentation/d/1xD41VDXdN845ILBfFly7EvbuhbXWVoho0KHNQPUrQvo/edit" target="_blank"><strong>Team slides</strong></a></div>
</div>
<a href="https://arxiv.org/abs/2511.02101" target="_blank" class="shrink-0 ml-auto !border-0"><img src="./figures/papers/s3p3-intrinsic-dim.png" alt="First page of the paper" class="h-[3rem] w-auto rounded-sm border border-slate-300 bg-white shadow-sm" /></a>
</div>

<div class="flex gap-3 items-start px-3 py-1.5 rounded-lg border border-slate-200 bg-slate-50">
<div class="shrink-0 w-7 h-7 rounded-full bg-[#00447c] text-white flex items-center justify-center font-bold text-sm">4</div>
<div class="min-w-0 leading-snug text-[0.85rem]">
<div><strong>AlphaEarth Foundations:</strong> <a href="https://arxiv.org/abs/2507.22291" target="_blank">AlphaEarth Foundations: An Embedding Field Model for Accurate and Efficient Global Mapping from Sparse Label Data</a></div>
<div class="text-xs mt-0.5 opacity-85">Brown, Kazmierski, Pasquarella, Rucklidge et al. <em>arXiv 2025</em> · <a href="https://docs.google.com/presentation/d/1OL7Gv1N-ALLiIxmIQoBIam26-dJlLn9QQZWnyLWXXxs/edit" target="_blank"><strong>Team slides</strong></a></div>
</div>
<a href="https://arxiv.org/abs/2507.22291" target="_blank" class="shrink-0 ml-auto !border-0"><img src="./figures/papers/s3p4-alphaearth.png" alt="First page of the paper" class="h-[3rem] w-auto rounded-sm border border-slate-300 bg-white shadow-sm" /></a>
</div>

</div>

**Synthesis:** Implicit vs. explicit: what does each kind of embedding contain, and how do we evaluate it?
