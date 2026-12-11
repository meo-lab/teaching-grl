---
addons:
  - "../"
download: true
exportFilename: slides
export:
  waitUntil: load
  wait: 1000
  timeout: 120000
title: Geospatial Representation Learning
author: Marc Rußwurm
license: CC BY-NC 4.0
defaults:
  layout: bonn-content
layout: bonn-cover
subhead: Course Overview
---

# Geospatial Representation Learning

## Introduction and Kick-off

Winter Semester 2026/27  
Mobile Robotics, Geodesy and Geoinformation & Geodetic Engineering

---

# Three Phases: 

<div class="grid grid-cols-3 gap-4 mt-8">

<div class="p-4 rounded-xl border box-card box-1">
<h3>Phase 1: Lectures &amp; Labs <span class="box-icon i-carbon:education"></span></h3>

<div class="box-body">Build conceptual and technical foundations through lectures and hands-on exercises.</div>

<div class="box-body"><strong>Examination:</strong> final written exam on the course content.</div>
</div>

<div class="p-4 rounded-xl border box-card box-2">
<h3>Phase 2: Paper Analysis <span class="box-icon i-carbon:search-locate"></span></h3>

<div class="box-body">Analyze recent geospatial research papers in a simulated peer review: defend your own paper and review others.</div>

<div class="box-body"><strong>Examination:</strong> pass/fail paper presentation with questions.</div>
</div>

<div class="p-4 rounded-xl border box-card box-3">
<h3>Phase 3: Group Projects <span class="box-icon i-carbon:code"></span></h3>

<div class="box-body">Develop code and conduct a research-oriented geospatial analysis project in groups.</div>

<div class="box-body"><strong>Examination:</strong> four-page scientific paper.</div>
</div>

</div>

<div class="mt-8 text-xs">
<div class="mb-2 font-semibold">Bloom's cognitive levels across the course</div>

<div class="grid grid-cols-6 gap-1">
<div class="rounded border px-2 py-1 text-center course-bloom-level course-phase-1">Remember</div>
<div class="rounded border px-2 py-1 text-center course-bloom-level course-phase-1">Understand</div>
<div class="rounded border px-2 py-1 text-center course-bloom-level course-phase-1">Apply</div>
<div class="rounded border px-2 py-1 text-center course-bloom-level course-phase-2">Analyze</div>
<div class="rounded border px-2 py-1 text-center course-bloom-level course-phase-2">Evaluate</div>
<div class="rounded border px-2 py-1 text-center course-bloom-level course-phase-3">Create</div>
</div>

</div>


---

# Timeline at a Glance

<p class="course-meeting-times"><strong>Fridays:</strong> Lectures 10:00–12:00 in HS VIII (Meckenheimer Allee 172)*<br>Labs / Paper analysis 13:00–15:00 in Seminarraum 2.003 (Nußallee 1)<br><small>* Lectures 2 (October 30) and 7 (December 11) are in HS IX (same floor).</small></p>

<div class="course-gantt">

<div class="course-gantt-grid course-gantt-weeks">
<div class="course-gantt-axis-label">Course week</div>
<div>1</div><div>2</div><div>3</div><div>4</div><div>5</div><div>6</div><div>7</div>
<div>8</div><div>9</div><div>10</div><div>11</div><div>12</div><div>13</div><div>14</div><div>15</div>
</div>

<div class="course-gantt-grid course-gantt-calendar course-gantt-dates">
<div class="course-gantt-axis-label">Event date</div>
<div>Oct 16</div><div>Oct 23</div><div>Oct 30</div><div>Nov 6</div><div>Nov 13</div><div>Nov 20</div><div>Nov 27</div>
<div>Dec 4</div><div>Dec 11</div><div>Dec 18</div><div class="course-gantt-break">Christmas<br>+ Jan 8</div><div>Jan 15</div><div>Jan 22</div><div>Jan 29</div><div>Feb 5</div>
</div>

<div class="course-gantt-grid course-gantt-row">
<div class="course-gantt-label">Phase 1: Lectures</div>
<div class="course-gantt-bar course-gantt-event phase-1" style="grid-column: 2;" title="Course introduction">Intro</div>
<CourseResource resource="lecture-1" href="./1-why-geospatial-representation-learning/" class="course-gantt-bar course-gantt-event phase-1" style="grid-column: 3;" title="Lecture 1">L1</CourseResource>
<CourseResource resource="lecture-2" href="./2-geospatial-data-images-maps-time-series/" class="course-gantt-bar course-gantt-event phase-1" style="grid-column: 4;" title="Lecture 2 — October 30, HS IX (same floor)">L2*</CourseResource>
<CourseResource resource="lecture-3" href="./3-data-representations/" class="course-gantt-bar course-gantt-event phase-1" style="grid-column: 5;" title="Lecture 3">L3</CourseResource>
<CourseResource resource="lecture-4" href="./4-machine-learning-on-data-representations/" class="course-gantt-bar course-gantt-event phase-1" style="grid-column: 6;" title="Lecture 4">L4</CourseResource>
<div class="course-gantt-cancelled" style="grid-column: 7;">No class</div>
<CourseResource resource="lecture-5" href="./5-generalization/" class="course-gantt-bar course-gantt-event phase-1" style="grid-column: 8;" title="Lecture 5">L5</CourseResource>
<CourseResource resource="lecture-6" href="./6-self-supervised-learning/" class="course-gantt-bar course-gantt-event phase-1" style="grid-column: 9;" title="Lecture 6">L6</CourseResource>
<CourseResource resource="lecture-7" href="./7-self-supervised-learning/" class="course-gantt-bar course-gantt-event phase-1" style="grid-column: 10;" title="Lecture 7 — December 11, HS IX (same floor)">L7*</CourseResource>
<div class="course-gantt-bar course-gantt-event phase-1" style="grid-column: 11;" title="Guest Lecture Frank Feng (Tessera) — December 18, 10:00–12:00">Guest</div>
</div>

<div class="course-gantt-grid course-gantt-row">
<div class="course-gantt-label">Phase 1: Labs</div>
<CourseResource resource="lab-1" href="./labs/lab-1/" class="course-gantt-bar course-gantt-event phase-1" style="grid-column: 3;" title="Lab 1">Lab 1</CourseResource>
<CourseResource resource="lab-2" href="./labs/lab-2/" class="course-gantt-bar course-gantt-event phase-1" style="grid-column: 4;" title="Lab 2">Lab 2</CourseResource>
<CourseResource resource="lab-3" href="./labs/lab-3/" class="course-gantt-bar course-gantt-event phase-1" style="grid-column: 5;" title="Lab 3">Lab 3</CourseResource>
<CourseResource resource="lab-4" href="./labs/lab-4/" class="course-gantt-bar course-gantt-event phase-1" style="grid-column: 6;" title="Lab 4">Lab 4</CourseResource>
<div class="course-gantt-cancelled" style="grid-column: 7;" aria-hidden="true"></div>
</div>

<div class="course-gantt-grid course-gantt-row">
<div class="course-gantt-label">Phase 2: Papers</div>
<div class="course-gantt-cancelled" style="grid-column: 7;" aria-hidden="true"></div>
<a href="./slides/paper-analysis/" class="course-gantt-bar course-gantt-event phase-2 no-underline" style="grid-column: 8;" title="Paper analysis kick-off — Session 1 papers assigned">Start</a>
<a href="./slides/paper-analysis/" class="course-gantt-bar course-gantt-event phase-2 no-underline" style="grid-column: 9;" title="Paper analysis 1 — Location Encoders and INRs">P1</a>
<a href="./slides/paper-analysis/" class="course-gantt-bar course-gantt-event phase-2 no-underline" style="grid-column: 10;" title="Paper analysis 2 — Implicit Earth Embeddings">P2</a>
<a href="./slides/paper-analysis/" class="course-gantt-bar course-gantt-event phase-2 no-underline" style="grid-column: 11;" title="Paper analysis 3 — Explicit Earth Embeddings">P3</a>
</div>

<div class="course-gantt-grid course-gantt-row">
<div class="course-gantt-label">Phase 3: Projects</div>
<div class="course-gantt-cancelled" style="grid-column: 7;" aria-hidden="true"></div>
<div class="course-gantt-bar phase-3" style="grid-column: 13 / span 4;">Group Projects</div>
</div>

<div class="course-section-spacer"></div>

## Presence and Examination Events

<div class="course-gantt-exams">
  <div class="course-gantt-exam phase-2">
    <strong>Paper Presentations pass/fail</strong>
    <span>Dec 4, 11 &amp; 18, 2026</span>
  </div>
  <div class="course-gantt-exam phase-1">
    <strong>Phase 1 Written exam</strong>
    <span>February 5th, 2027</span>
  </div>
  <div class="course-gantt-exam phase-3">
    <strong>Phase 3 paper deadline</strong>
    <span>Date: TBD</span>
  </div>
</div>

</div>

---

# Phase 1: Lectures and Labs

<div class="grid grid-cols-2 gap-6 mt-6">

<div class="p-5 rounded-xl border">
<h3>Lectures</h3>

**10:00–12:00 (s.t.)**

HS VIII (Meckenheimer Allee 172)\
<small>Lectures 2 (October 30) and 7 (December 11): HS IX (same floor).</small>

Presentation slides introduce the core concepts, terminology, and research context.

They provide the shared conceptual foundation for the hands-on work.
</div>

<div class="p-5 rounded-xl border">
<h3>Labs</h3>

**13:00–15:00**

Seminarraum 2.003 (Nußallee 1)

Interactive activities reinforce the lecture through self-directed, collaborative, and hands-on learning:

- Explore representations using PCA and t-SNE
- Collect, clean, and combine geodata
- Train and evaluate machine-learning models
- Investigate model architectures and explain them through peer teaching
</div>

</div>

---

# Phase 1: Overview - Lectures & Labs

<div class="phase-content-grid lecture-overview-grid">

<CourseResource resource="lecture-1" href="./1-why-geospatial-representation-learning/" class="phase-content-tile no-underline text-current hover:bg-gray-50">
<h3>Lecture 1</h3>
<strong>Representations</strong><br><span class="text-[.58rem] leading-snug text-gray-500 italic font-normal">What is a representation?</span>
</CourseResource>

<CourseResource resource="lecture-2" href="./2-geospatial-data-images-maps-time-series/" class="phase-content-tile no-underline text-current hover:bg-gray-50">
<h3>Lecture 2</h3>
<strong>Geospatial Data</strong><br><span class="text-[.58rem] leading-snug text-gray-500 italic font-normal">What is geodata?</span>
</CourseResource>

<CourseResource resource="lecture-3" href="./3-data-representations/" class="phase-content-tile no-underline text-current hover:bg-gray-50">
<h3>Lecture 3</h3>
<strong>Data Representations</strong><br><span class="text-[.58rem] leading-snug text-gray-500 italic font-normal">Describing places as feature vectors</span>
</CourseResource>

<CourseResource resource="lecture-4" href="./4-machine-learning-on-data-representations/" class="phase-content-tile no-underline text-current hover:bg-gray-50">
<h3>Lecture 4</h3>
<strong>Machine Learning on Data Representations</strong><br><span class="text-[.58rem] leading-snug text-gray-500 italic font-normal">Learning on fixed representations</span>
</CourseResource>

<CourseResource resource="lecture-5" href="./5-generalization/" class="phase-content-tile no-underline text-current hover:bg-gray-50">
<h3>Lecture 5</h3>
<strong>Generalization</strong><br><span class="text-[.58rem] leading-snug text-gray-500 italic font-normal">Learning beyond memorization</span>
</CourseResource>

<CourseResource resource="lecture-6" href="./6-self-supervised-learning/" class="phase-content-tile no-underline text-current hover:bg-gray-50">
<h3>Lecture 6</h3>
<strong>Learning from Structured Data</strong><br><span class="text-[.58rem] leading-snug text-gray-500 italic font-normal">From deep architectures to self-supervised learning</span>
</CourseResource>

<CourseResource resource="lecture-7" href="./7-self-supervised-learning/" class="phase-content-tile no-underline text-current hover:bg-gray-50">
<h3>Lecture 7</h3>
<strong>Self-Supervised Learning</strong><br><span class="text-[.58rem] leading-snug text-gray-500 italic font-normal">Learning from the data itself</span>
</CourseResource>


</div>


<div class="phase-content-grid lab-overview-grid">


<CourseResource resource="lab-1" href="./labs/lab-1/" class="phase-content-tile no-underline text-current hover:bg-gray-50">
<h3>Lab 1</h3>
Visualizing high-dimensional representations
</CourseResource>

<CourseResource resource="lab-2" href="./labs/lab-2/" class="phase-content-tile no-underline text-current hover:bg-gray-50">
<h3>Lab 2</h3>
Geodata Scavanger Hunt
</CourseResource>

<CourseResource resource="lab-3" href="./labs/lab-3/" class="phase-content-tile no-underline text-current hover:bg-gray-50">
<h3>Lab 3</h3>
Machine Learning on Geospatial Data.
</CourseResource>

<CourseResource resource="lab-4" href="./labs/lab-4/" class="phase-content-tile no-underline text-current hover:bg-gray-50">
<h3>Lab 4</h3>
Practical: Supervised Deep Learning
</CourseResource>


</div>



---

# Guest Lecture: Frank Feng on TESSERA

<p class="course-meeting-times"><strong>December 18, 10:00–12:00</strong> in HS VIII (lecture slot)</p>

<div class="grid grid-cols-[1fr_1.15fr] gap-8 mt-4 items-start">

<div>
<div class="flex items-center gap-4 mb-3">
<img src="/images/guest-frank-feng.png" alt="Zhengpeng (Frank) Feng" class="w-20 h-20 rounded-full object-cover" />
<div class="text-xs leading-snug">
<strong class="text-sm">Zhengpeng (Frank) Feng</strong><br>
PhD student, Energy and Environment Group<br>
Computer Science, University of Cambridge
</div>
</div>

<div class="text-xs">

**TESSERA**: *Temporal Embeddings of Surface Spectra for Earth Representation and Analysis* (CVPR 2026)

- Self-supervised foundation model that encodes Sentinel-1/2 **time series** per pixel
- Open, precomputed **global embeddings at 10 m**, annually 2017–2025
- Request a bounding box via **GeoTessera**, then train lightweight models on the embeddings
- TESSERA v2: scaling study and distilled Matryoshka embeddings

</div>

<div class="text-[.6rem] mt-2 text-gray-500">
<a href="https://geotessera.org/">geotessera.org</a> · <a href="https://arxiv.org/abs/2506.20380">arXiv:2506.20380</a> · <a href="https://frankfeng-23.github.io/">frankfeng-23.github.io</a>
</div>
</div>

<figure class="m-0">
<img src="/images/tessera.png" alt="TESSERA workflow: request a bounding box via GeoTessera, download embeddings, apply a model zoo; global embedding map for 2024 and benchmark radar chart" class="max-h-[18rem] mx-auto" />
<figcaption class="text-[.55rem] text-gray-500 text-center">Figure: Feng et al., TESSERA (CVPR 2026)</figcaption>
</figure>

</div>

---
layout: bonn-two-cols-header
---


# Phase 2: Paper Analysis

<div class="phase-content-grid paper-analysis-resources">

<a href="./slides/paper-analysis/" class="phase-content-tile paper-analysis-resource no-underline text-current hover:bg-gray-50">
<carbon-presentation-file class="paper-analysis-resource-icon" aria-hidden="true" />
<span><strong>Paper Analysis slides</strong><br><span class="paper-analysis-resource-detail">Open the session deck</span></span>
</a>

<a href="https://ecampus.uni-bonn.de/go/file/4363794/download" target="_blank" class="phase-content-tile paper-analysis-resource no-underline text-current hover:bg-gray-50">
<carbon-document-pdf class="paper-analysis-resource-icon" aria-hidden="true" />
<span><strong>Paper assignments</strong><br><span class="paper-analysis-resource-detail">PDF on eCampus</span></span>
</a>

</div>

::left::

## Format: A Simulated Peer Review

Three teams of six keep their team; roles rotate each session.

1. **Prepare (one week):** Your team studies its paper and creates the slides together. First authors know the methods and experiments in depth; last authors know the introduction and related work.
2. **Present (15 min):** Your team presents its paper.
3. **Review and defend (20 min):** Last authors of the other teams ask critical questions; your team defends the paper.



::right::

## Three Topics

| Session | Present | Topic and papers |
| --- | --- | --- |
| **1** | Dec 4 | **Location Encoders and INRs**<br>Sphere2Vec · SH + SIREN · Spatial INR |
| **2** | Dec 11 | **Implicit Earth Embeddings**<br>GeoCLIP · SatCLIP · TTE |
| **3** | Dec 18 | **Explicit Earth Embeddings**<br>Galileo · TESSERA · Intrinsic Dimension |

---

# Phase 3: Group Projects

**Groups of five · One research question · One four-page scientific paper**

<div class="phase-content-grid lecture-overview-grid mt-4">

<div class="phase-content-tile">
<h3>Solar Fields</h3>
Map solar expansion on farmland.
</div>

<div class="phase-content-tile">
<h3>Border Landscapes</h3>
Compare farming landscapes across European borders.
</div>

<div class="phase-content-tile">
<h3>Plastic Currents</h3>
Explore potential plastic sources and sinks along the Rhine.
</div>

<div class="phase-content-tile">
<h3>Earth Economies</h3>
Connect landscape embeddings with production and trade.
</div>

<div class="phase-content-tile">
<h3>Embedding Seasons</h3>
Detect double versus triple cropping in southern Brazil.
</div>

<div class="phase-content-tile">
<h3>Generative Fields</h3>
Generate satellite imagery from field maps in India.
</div>

</div>

<div class="mt-4 p-3 rounded-xl border text-sm">
<strong>Paper:</strong> Question &amp; hypothesis → Experiment &amp; baselines → Results &amp; limitations<br>
<strong>Reproducibility:</strong> GitHub repository with code and a short README.
</div>

<div class="mt-2 text-xs">
<a href="https://docs.google.com/document/d/1-6uXiFvE93s0HY87o6teCeBA-XZNOWYYWsfxtIMpehc/edit" target="_blank" rel="noopener noreferrer">Project descriptions and evaluation rubric ↗</a>
</div>

---

# AI policy

<div class="mt-6 text-2xl font-bold">
The goal of this course is for you to think.
</div>

<div class="mt-6 text-lg leading-relaxed">
You are encouraged to use ChatGPT, Claude, Gemini, and other AI tools to:
</div>

- Retrieve information and explore new ideas
- Structure **your own thoughts**
- Discuss concepts with an LLM agent to sharpen your understanding

<div class="mt-6 text-lg leading-relaxed">
Labs and exercises are designed to be interactive, and the exam is handwritten. AI agents cannot do the thinking or complete these activities for you.
</div>

---
layout: bonn-section
sectionColor: "#00457c"
section: who-is-in-the-room
sectionTitle: Who’s in the Room?
---

#  Who’s in the Room?

---

# Teachers

<div class="grid grid-cols-3 gap-16 mt-10 text-center">
  <div>
    <img src="/images/teacher-marc.jpg" alt="Marc Rußwurm" class="w-44 h-44 mx-auto rounded-full object-cover object-top" />
    <div class="mt-4 text-xl font-bold">Marc Rußwurm</div>
    <div class="mt-1 text-base">Professor</div>
  </div>
  <div>
    <img src="/images/teacher-sawssen.png" alt="Sawssen Hannachi" class="w-44 h-44 mx-auto rounded-full object-cover object-top" />
    <div class="mt-4 text-xl font-bold">Sawssen Hannachi</div>
    <div class="mt-1 text-base">Doctoral Researcher</div>
  </div>
  <div>
    <img src="/images/teacher-gabriele.jpeg" alt="Gabriele Tijunaityte" class="w-44 h-44 mx-auto rounded-full object-cover object-top" />
    <div class="mt-4 text-xl font-bold">Gabriele Tijunaityte</div>
    <div class="mt-1 text-base">Doctoral Researcher</div>
  </div>
</div>

<!--
Portraits: https://meo-lab.com/
Marc: https://meo-lab.com/assets/images/members/marc.jpg (Photo: Gregor Hübl/Universität Bonn)
Sawssen: https://meo-lab.com/assets/images/members/sawssen.png
Gabriele: https://meo-lab.com/assets/images/members/gabriele.jpeg
-->

---

# What about you? - Live Understanding Pulse

<div class="mt-2 text-lg leading-relaxed max-w-3xl">
Throughout this course, I will show this widget to touch base on your level of understanding. It synchronizes across all devices, including in-class and virtual participants.
</div>

<div class="mt-1 text-l font-bold">
Try it out - click on the line:
</div>

<div class="mt-0 flex justify-center">
  <UnderstandingPulse
    session-id="rootslide-demo"
    poll-id="understanding-pulse-test"
    left-label="I am completely lost"
    right-label="I fully understand"
    instruction="Click on the line to vote."
    :kernel-amplitude="12"
  />
</div>

<div class="mt-1 text-lg leading-relaxed max-w-3xl">
This gives me feedback during class and also tracks the general understandability of the slides, so I can improve them in future iterations.
</div>

<!--
<UnderstandingPulse
  session-id="lecture-01-test"
  poll-id="ready-check"
  left-label="Not ready"
  right-label="Ready"
  instruction="Are you ready to continue?"
/>
-->

---

# What is your study field?

Click the category that best describes your study programme.

<div class="mt-12 w-full study-field-poll">
  <UnderstandingPulse
    session-id="course-overview-background"
    poll-id="study-field"
    :comparison-values="[0.125,0.375,0.375,0.375,0.375,0.375,0.375,0.625,0.625,0.625,0.625,0.625,0.625,0.625]"
    :categories="['Geodesy & Geoinformation', 'Geodetic Engineering', 'Mobile Robotics', 'Other']"
    instruction="Select your study field"
  />
</div>

<div class="absolute left-14 bottom-5 text-[0.6rem] text-gray-500">Light gray fill: responses of the 14 participants on 16 October 2026 (10:00–12:00), last vote per person.</div>

---

# I can train Transformer models

<div class="absolute inset-x-14 top-1/2 -translate-y-1/2">
  <UnderstandingPulse
    full-width
    session-id="course-overview-background"
    poll-id="train-transformer"
    :comparison-values="[0.030,0.031,0.047,0.057,0.067,0.079,0.082,0.269,1.000]"
    left-label="which movie?"
    right-label="sure!"
    instruction="Click on the line to vote."
  />
</div>

<div class="absolute left-14 bottom-5 text-[0.6rem] text-gray-500">Light gray fill: responses of the 9 participants on 16 October 2026 (10:00–12:00), last vote per person.</div>


---

# I can write a PyTorch data loader

<div class="absolute inset-x-14 top-1/2 -translate-y-1/2">
  <UnderstandingPulse
    full-width
    session-id="course-overview-background"
    poll-id="pytorch-data-loader"
    :comparison-values="[0.023,0.076,0.105,0.158,0.260,0.271,0.300,0.303,0.332,0.466,0.510,0.514,0.612,0.920,0.950,1.000]"
    left-label="what is PyTorch?"
    right-label="sure, but I prefer JAX"
    instruction="Click on the line to vote."
  />
</div>

<div class="absolute left-14 bottom-5 text-[0.6rem] text-gray-500">Light gray fill: responses of the 16 participants on 16 October 2026 (10:00–12:00), last vote per person.</div>

---

# I can explain coordinate reference systems

<div class="absolute inset-x-14 top-1/2 -translate-y-1/2">
  <UnderstandingPulse
    full-width
    session-id="course-overview-background"
    poll-id="coordinate-reference-systems"
    :comparison-values="[0.206,0.614,0.661,0.751,0.861,0.871,0.878,0.900,0.926,0.934,0.943,0.961,0.965,0.969,1.000]"
    left-label="coordinate?"
    right-label="sure, which one? WGS84?"
    instruction="Click on the line to vote."
  />
</div>

<div class="absolute left-14 bottom-5 text-[0.6rem] text-gray-500">Light gray fill: responses of the 15 participants on 16 October 2026 (10:00–12:00), last vote per person.</div>

---
layout: learning-outcomes
mode: before
meeting: course-overview
section: course-format
sectionTitle: Course organization
---

# Course Learning Outcomes

<div class="absolute left-14 bottom-5 text-[0.6rem] text-gray-500">Light gray fill: responses of the 16 participants on 16 October 2026 (10:00–12:00), last vote per person.</div>

<LearningOutcome id="principles" :comparison-values="[0.036,0.058,0.097,0.139,0.227,0.315,0.315,0.335,0.420,0.481,0.495,0.545,0.752,0.861]">
<strong>Explain</strong> geospatial representations and embeddings, including their potential and limitations.
</LearningOutcome>

<LearningOutcome id="geodata" :comparison-values="[0.175,0.384,0.425,0.438,0.460,0.504,0.516,0.554,0.566,0.839,0.864,0.929,0.950,1.000]">
<strong>Compare and curate</strong> geospatial datasets from imagery, time series, GIS, and socio-economic sources.
</LearningOutcome>

<LearningOutcome id="workflows" :comparison-values="[0.020,0.043,0.209,0.263,0.264,0.304,0.342,0.496,0.507,0.612,0.646,0.703,0.727,0.794,1.000]">
<strong>Implement</strong> Python ML workflows with fixed and learned geospatial representations.
</LearningOutcome>

<LearningOutcome id="evaluation" :comparison-values="[0.207,0.213,0.343,0.367,0.400,0.457,0.478,0.511,0.548,0.556,0.566,0.577,0.779]">
<strong>Evaluate</strong> models for environmental applications: performance, generalization, and task suitability.
</LearningOutcome>

<LearningOutcome id="research-papers" :comparison-values="[0.159,0.179,0.283,0.377,0.406,0.517,0.522,0.523,0.538,0.553,0.663,0.725,0.760]">
<strong>Critically assess</strong> research on geospatial representations, foundation models, and Earth embeddings.
</LearningOutcome>

<LearningOutcome id="research-project" :comparison-values="[0.132,0.222,0.287,0.432,0.474,0.530,0.683,0.727,0.786,0.903,0.957,0.966,0.982]">
<strong>Conduct</strong> a group research project and communicate methods, results, and limitations.
</LearningOutcome>

---
layout: bonn-section
sectionColor: "#00457c"
section: why-this-course
sectionTitle: Why this course?
---

# Why this course?

---
class: course-intro
---

# The Earth faces global challenges

<div class="intro-challenges">
  <figure><img src="../../assets/course-introduction/image3.gif" alt="Animated satellite time series of urban expansion" /><figcaption>Urbanization</figcaption></figure>
  <img class="intro-earth" src="../../assets/course-introduction/image5.png" alt="The Earth viewed from space" />
  <figure><img src="../../assets/course-introduction/image4.gif" alt="Animated satellite time series of deforestation" /><figcaption>Deforestation</figcaption></figure>
</div>

<div class="intro-message"><strong>We need to analyze geodata at large scale</strong><br />to inform policies on biodiversity, food security, human health, and livelihoods.</div>

<div class="intro-credit">Images: Google Earth Engine Time Series Gallery · Adapted from the Open Earth Monitor talk, October 2026.</div>

<!-- Source: why_need_representations.pptx, slide 1. Original GIFs retained. -->

---
class: course-intro
---

# Observing the Earth at unprecedented scales

<div class="intro-satellite-archive">
  <img src="../../assets/course-introduction/image6.jpeg" alt="Timeline of Earth observation missions from ESA" />
  <div class="intro-archive-caption">Sentinel-2 archive: <strong>45 petabytes</strong><br />Growing by <strong>4 PB per year</strong><small>Figures reported in the October 2026 talk</small></div>
</div>

<div class="intro-credit">Image: European Space Agency · Archive figures reproduced from the source talk.</div>

<!-- Source: why_need_representations.pptx, slide 2. Figures are source-talk values, not a live estimate. -->

---
class: course-intro
---

# We need effective representations of heterogeneous geodata

<div class="intro-representation-flow">
  <img class="intro-flow-earth" src="../../assets/course-introduction/image5.png" alt="The Earth" />
  <div class="intro-flow-arrow" aria-hidden="true"></div>
  <div class="intro-geodata"><strong>Geodata</strong><div class="intro-stack"><img src="../../assets/course-introduction/image28.png" alt="Geospatial image tile" /><img src="../../assets/course-introduction/image29.png" alt="Additional geospatial observations" /><img src="../../assets/course-introduction/image30.png" alt="Geospatial data layer" /><img src="../../assets/course-introduction/image31.png" alt="Map data layer" /></div></div>
  <div class="intro-embedding"><strong>Effective geospatial<br />representations</strong><img src="../../assets/course-introduction/image33.gif" alt="Animated globe of geospatial representations" /></div>
  <strong class="intro-decisions">Informed<br />decisions</strong>
</div>
<div class="intro-flow-captions"><span>Geospatial data from ground, air, and space<br />at enormous scale</span><span>Modern <br>data representations learning</br> with deep neural networks</span> </div>

<!-- Source: why_need_representations.pptx, slide 10. Original images and animated globe retained. Source data-store and arrow geometry reconstructed in editable HTML/CSS. Source describes thousands of petabytes; phrased qualitatively here without introducing a new estimate. -->

---
class: course-intro
---

# Finding meteorites in Antarctic blue ice

<div class="intro-antarctica">
  <div><div class="intro-person"><img src="../../assets/course-introduction/image12.png" alt="Veronica Tollenaar" /><span>Veronica Tollenaar<br />Vrije Universiteit Brussel</span></div><img class="intro-ice-detail" src="../../assets/course-introduction/image11.png" alt="Blue-ice prediction, uncertainty, radar backscatter, and satellite imagery" /></div>
  <img class="intro-ice-map" src="../../assets/course-introduction/image10.png" alt="Antarctic blue-ice mapping results and regional detail maps" />
</div>
<div class="intro-credit">Tollenaar, V., Zekollari, H., Pattyn, F., Rußwurm, M., Kellenberger, B., Lhermitte, S., Izeboud, M., &amp; Tuia, D. (2024). Where the White Continent Is Blue: Deep Learning Locates Bare Ice in Antarctica. <em>Geophysical Research Letters</em>, 51(3), e2023GL106285. <a href="https://doi.org/10.1029/2023GL106285">doi:10.1029/2023GL106285</a></div>

<!-- Source: why_need_representations.pptx, slide 4. -->

---
class: course-intro
---

# Pollution monitoring

<div class="intro-two-images">
  <figure><img src="../../assets/course-introduction/image7.png" alt="Plastic litter at Cuttings Beach, Durban" /><figcaption>Cuttings Beach, Durban, South Africa<br />Image: Lisa Guastella</figcaption></figure>
  <figure><img src="../../assets/course-introduction/image8.png" alt="Examples of entangled plastics and free-floating plastics among water hyacinths" /></figure>
</div>
<div class="intro-person"><img src="../../assets/course-introduction/image9.png" alt="Giel Hagenbeek" /><span>Giel Hagenbeek · Wageningen University &amp; Research</span></div>
<div class="intro-credit">Hagenbeek, G. W., van Emmerik, et al., including Rußwurm, M. (2026). Exploring transferability of plastic-water hyacinth interaction and detection in rivers. <em>iScience</em>, 29(6).</div>

<!-- Source: why_need_representations.pptx, slide 3. -->

---
class: course-intro
---

# Detecting litter in open waters

<div class="intro-marine">
  <figure><img src="../../assets/course-introduction/image7.png" alt="Marine litter washed ashore at Cuttings Beach" /><figcaption>Cuttings Beach, Durban · Image: Lisa Guastella</figcaption><div class="intro-satellite-label"><img src="../../assets/course-introduction/image14.svg" alt="Satellite" />Sentinel-2 satellite</div></figure>
  <video controls muted loop playsinline preload="none" poster="../../assets/course-introduction/image13.png" aria-label="Marine debris detection demonstration"><source src="../../assets/course-introduction/marine-debris.mp4" type="video/mp4" /></video>
</div>
<div class="intro-credit">Rußwurm, M., Venkatesa, S. J., &amp; Tuia, D. (2023). Large-scale detection of marine debris in coastal areas with Sentinel-2. <em>iScience</em>, 26(12). <a href="https://go.epfl.ch/marinedebrisdetector">Marine debris detector</a></div>

<!-- Source: why_need_representations.pptx, slide 5. Original movie remuxed without re-encoding; controls allow deliberate playback. -->

---
class: course-intro
---

# Tracking litter patches across sensors

<div class="intro-person intro-person-right"><img src="../../assets/course-introduction/image17.png" alt="Gabrielė Tijūnaitytė" /><span>Gabrielė Tijūnaitytė · Wageningen, Bonn</span></div>
<div class="intro-tracking"><img src="../../assets/course-introduction/image16.png" alt="Marine litter patches observed in overlapping satellite acquisitions" /><img src="../../assets/course-introduction/image15.png" alt="Dual-encoder model for matching patches across sensors" /></div>
<div class="intro-credit">Tijūnaitytė, G., Dalsasso, E., &amp; Rußwurm, M. (2026). Cross-Sensor Matching of Marine Litter Patches in Satellite Double Acquisitions. ECCV Marine Vision Workshop (MaVi).</div>

<!-- Source: why_need_representations.pptx, slide 6. -->

---
class: course-intro
---

# Text-based image retrieval on camera traps

<div class="intro-retrieval">
  <div><p>Trained on the Snapshot Serengeti camera-trap dataset (Swanson et al., 2015) with more than <strong>seven million images</strong>.</p><div class="intro-person"><img src="../../assets/course-introduction/image19.jpg" alt="Valentin Gabeff" /><span>Valentin Gabeff · EPFL</span></div></div>
  <img src="../../assets/course-introduction/image18.png" alt="WildCLIP models connect camera-trap images with text descriptions for retrieval" />
</div>
<div class="intro-credit">Gabeff, V., Rußwurm, M., Tuia, D., &amp; Mathis, A. (2024). WildCLIP: Scene and animal attribute retrieval from camera trap data with domain-adapted vision-language models. <em>International Journal of Computer Vision</em>, 132(9), 3770–3786.</div>

<!-- Source: why_need_representations.pptx, slide 7. -->

---
class: course-intro
---

# Tree species classification

<div class="intro-person intro-person-right"><img src="../../assets/course-introduction/image21.jpeg" alt="Takayuki Ishikawa" /><span>Takayuki Ishikawa · WUR MSc student</span></div>
<div class="intro-trees"><img src="../../assets/course-introduction/tree-species-chart.svg" alt="Comparison of tree-species classification results using deep embeddings" /><img src="../../assets/course-introduction/image22.png" alt="Detailed tree-species map of a forest region" /><img src="../../assets/course-introduction/image20.png" alt="Dutch Forest Inventory locations and the detailed study region" /></div>
<div class="intro-credit">Ishikawa, T., Bonannella, C., Lerink, B. J. W., &amp; Rußwurm, M. (2026). Assessing the effectiveness of deep embeddings for tree species classification in the Dutch Forest Inventory. <em>Science of Remote Sensing</em>, 14, 100498. <a href="https://doi.org/10.1016/j.srs.2026.100498">doi:10.1016/j.srs.2026.100498</a></div>

<!-- Source: why_need_representations.pptx, slide 8. Source chart recovered from the PDF embedded in image23.emf and converted to SVG; original EMF also retained. -->

---
class: course-intro
---

# Forest change in the Swiss Alps

<p class="intro-forest-summary">Historic aerial photos (1946–2020) reveal forest gains at high altitudes as the tree line advances upwards with a warming climate.</p>

<div class="intro-forest">
  <div class="intro-data"><strong>Historic aerial imagery</strong><br>2,660 tiles<br>1 km × 1 km<br>12–20 time steps</div>
  <img src="../../assets/course-introduction/image25.png" alt="Forest gains across a sequence of aerial photographs from 1946 to 2020" />
</div>
<div class="intro-credit">Thien-Anh Nguyen · EPFL · Research example reproduced from the source talk, slide 9.</div>

<!-- Source: why_need_representations.pptx, slide 9. -->

---

# See you next Friday for Lecture 1!

## Representations: What is a representation?

We will explore how images, words, and places can be represented.

<div class="mt-8">
<strong>10:00–12:00 (s.t.) · HS VIII</strong><br>
Meckenheimer Allee 172
</div>

<div class="absolute bottom-0 inset-x-14">
  <UnderstandingPulse
    full-width
    session-id="course-overview-background"
    poll-id="course-excitement"
    :comparison-values="[0.025,0.732,0.757,0.841,0.872,0.873,0.925,0.929,0.990,0.991,0.994,1.000,1.000]"
    left-label="Oh god, where did I sign up?"
    right-label="I am excited about the course!"
    instruction="Click on the line to vote."
  />
</div>

<div class="absolute left-14 bottom-5 text-[0.6rem] text-gray-500">Light gray fill: responses of the 13 participants on 16 October 2026 (10:00–12:00), last vote per person.</div>
