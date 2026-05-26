## Directory Structure

```
d:\Workspace\ARP-SPOOFING\
├── .claude\
│   └── settings.json       ← ARS plugin enabled here (do not delete)
├── papers\
│   ├── detection\           ← put PDF papers about detection methods here
│   └── datasets\            ← put PDF papers about datasets here
├── notes\                   ← Claude writes session summaries and paper notes here
├── exports\                 ← Claude writes drafts, comparison tables, final outputs here
├── CLAUDE.md                ← auto-loaded every session (project context + ARS commands)
├── ARS-GUIDE.md             ← full guide for using the ARS plugin
├── USAGE.md                 ← manual prompt examples
└── SETUP.md                 ← this file
```

---

## Available Slash Commands

These commands activate the Academic Research Skills pipeline:

```
/ars-plan              ← start here: plan paper structure
/ars-lit-review        ← find and synthesize literature
/ars-outline           ← create detailed outline
/ars-full              ← run full pipeline (research → write → review → finalize)
/ars-abstract          ← write bilingual abstract
/ars-revision-coach    ← analyze reviewer comments
/ars-revision          ← revise draft
/ars-citation-check    ← verify all citations
/ars-format-convert    ← export to LaTeX / DOCX
/ars-disclosure IEEE   ← generate AI-usage statement
```

Full documentation: see [ARS-GUIDE.md](ARS-GUIDE.md)

---

## Verify Everything Works

Open Claude Code in this directory and ask:
```
What is this research project about? What files and notes do we have so far?
```

Claude should:
1. Describe the ARP Spoofing research context
2. Report what's in `notes/`, `exports/`, and `papers/`
3. Mention the ARS plugin is available
