# Supplementary guides

Two LaTeX documents for the instructor and the teaching assistant:

- `evaluation_guide.tex`: what was submitted, where each item is, and how to check it.
- `execution_guide.tex`: how to run the project (Path A: the submitted sample; Path B: rebuild the data on one computer;
  Path C: two-computer Spark and HDFS).

Both use `guide_preamble.tex`. Build them from the repository root with `tectonic` (or `pdflatex`):

```bash
bash scripts/build_guides.sh      # writes docs/guides/evaluation_guide.pdf and execution_guide.pdf
```

The PDFs are build outputs and are not tracked. `python scripts/package_submission.py --guides` builds them again, checks
them (readable, right title, no UCID, no private network address, no machine path) and adds them to the hand-in folder
as `DupHunter_Group4_Evaluation_Guide.pdf` and `DupHunter_Group4_Execution_Guide.pdf`.
