# Sources

These are the only sources that the agent cites on methodology. On 10 December 2026 we opened every URL and looked up every DOI in Crossref or DataCite. The questions in `questions.md` are written in our own words. Experimentology allows no commercial reuse, Adcock and Collier and Maxwell are under publisher copyright, and the manifesto and the Post45 style guide state no licence, so quote these sparingly and link to them.

To add a source, add it here with the date you checked it, then cite it in `questions.md` or in a skill.

## Handbooks

- **Experimentology.** Frank, M. C., Braginsky, M., Cachia, J., Coles, N. A., Hardwicke, T. E., Hawkins, R. D., Mathur, M. B. & Williams, R. (2025). *Experimentology: An Open Science Approach to Experimental Psychology Methods.* Stanford University; also MIT Press. https://doi.org/10.25936/3JP6-5M50, read at https://experimentology.io (version updated 9 November 2026). CC BY-NC 4.0. Cited by chapter and section number, with the section's URL; the section numbers are those of that version.
- **The Turing Way.** The Turing Way Community (2025). *The Turing Way: A handbook for reproducible, ethical and collaborative research.* Zenodo. https://doi.org/10.5281/zenodo.3233853, read at https://book.the-turing-way.org. CC BY 4.0 (text), MIT (code). Cited by page URL.
- **Data Hazards.** The Data Hazards project, labels version 1.1 (21 June 2024). https://datahazards.com/labels.html. CC BY 4.0. Eleven general labels: General, Automates Decision Making, Danger of Misuse, Difficult to Understand, High Environmental Cost, Lacks Community Involvement, Lacks Informed Consent, May Cause Direct Harm, Ranks or Classifies People, Reinforces Existing Biases, Risk to Privacy.

## Concepts, questions and measurement

- Adcock, R. & Collier, D. (2001). Measurement validity: a shared standard for qualitative and quantitative research. *American Political Science Review* 95(3), 529–546. https://doi.org/10.1017/S0003055401003100
- Booth, W. C., Colomb, G. G., Williams, J. M., Bizup, J. & FitzGerald, W. T. (2016). *The Craft of Research*, 4th ed. University of Chicago Press, ch. 3, "From Topics to Questions". The X/Y/Z sentence in `worksheets.md` is a paraphrase; the page was not checked.
- Maxwell, J. A. (2009). Designing a qualitative study. In L. Bickman & D. J. Rog (eds), *The SAGE Handbook of Applied Social Research Methods*, 2nd ed., pp. 214–253. Page numbers are those of the PDF at https://study.sagepub.com/sites/default/files/sk_book_chapter_designing_a_qualitative_study.pdf (38 pages).
- Owens, T. (2014). Where to start? On research questions in the digital humanities. 22 August. https://trevorowens.org/2014/08/22/where-to-start-on-research-questions-in-the-digital-humanities/
- Pichler, A. & Reiter, N. (2022). From concepts to texts and back: operationalization as a core activity of digital humanities. *Journal of Cultural Analytics* 7(4). https://doi.org/10.22148/001c.57195. CC BY. Page numbers are those of the journal's PDF.
- Erlin, M., Piper, A., Knox, D., Pentecost, S., Drouillard, M., Powell, B. & Townson, C. (2021). Cultural capitals: modeling "minor" European literature. *Journal of Cultural Analytics* 6(1), 83–116. https://doi.org/10.22148/001c.21182
- Agapitos, P. & van Cranenburgh, A. (2024). A stylometric analysis of Seneca's disputed plays: authorship verification of *Octavia* and *Hercules Oetaeus*. *Journal of Computational Literary Studies* 3(1). https://doi.org/10.48694/jcls.3919. CC BY. The source of `example-seneca.md`.
- `worksheets.md` in this folder: the two worksheets and notes from the lecture on research questions in the Thesis Lab of the Digital Humanities master, University of Groningen, 2026–27.

## Annotation, by people and by LLMs

- Röttger, P., Vidgen, B., Hovy, D. & Pierrehumbert, J. (2022). Two contrasting data annotation paradigms for subjective NLP tasks. *Proceedings of NAACL 2022*, 175–190. https://doi.org/10.18653/v1/2022.naacl-main.13
- Basile, V. et al. *The Perspectivist Data Manifesto.* http://pdai.info (no date; no licence stated). Disagreement among annotators of subjective phenomena is information: publish the labels without aggregating them, and do not evaluate only against an aggregated gold standard.
- Ocampo, B., Caselli, T. & Ceolin, D. (2026). When hate meets facts: LLMs-in-the-loop for check-worthiness detection. *Proceedings of EMNLP 2026*, 3380–3397. https://aclanthology.org/2026.emnlp-main.146 (DOI 10.18653/2026.emnlp-main.146, as registered in Crossref). Code and data: https://github.com/benjaminocampo/wsf_arg_plus. Section 3.2: prescriptive guidelines; three runs per item and a majority vote; a judge, blind to the source of the labels, when the runs disagree or the LLM and the first annotator disagree; open-weight models only, for replicability. Section 5.2: validation against full human annotation.
- Baumann, J., Röttger, P., Urman, A., Wendsjö, A., Plaza-del-Arco, F. M., Gruber, J. B. & Hovy, D. (2025). Large language model hacking: quantifying the hidden risks of using LLMs for text annotation. arXiv:2509.08825, version 2 (6 October 2025). https://arxiv.org/abs/2509.08825. Across 37 tasks and 18 models, about a third of conclusions drawn from state-of-the-art models' labels were wrong, half with small models; an analysis of a hundred human labels gave a false positive in about 10% of the cases, against 30 to 38% with LLM labels alone or mixed with human labels without a statistical correction. Recommendations: fix the model, prompt and selection criteria in advance, report every configuration tried, use human labels, and take particular care with results near p = 0.05.
- Bamman, D., Chang, K. K., Lucy, L. & Zhou, N. (2024). On classification with large language models in cultural analytics. *Proceedings of CHR 2024.* https://arxiv.org/abs/2410.12029
- ellf (Explosion). Documentation, https://ellf.ai/docs, and templates, https://ellf.ai/docs/templates and https://github.com/explosion/ellf-templates (MIT). The method of `code/tools/agreement.py sample` follows the templates' evaluation script; the code is written anew.

From the manifesto's reading list, cited by annotation-design for further reading; these were not read one by one for this template:

- Artstein, R. & Poesio, M. (2008). Inter-coder agreement for computational linguistics. *Computational Linguistics* 34(4), 555–596. https://doi.org/10.1162/coli.07-034-R2
- Aroyo, L. & Welty, C. (2015). Truth is a lie: crowd truth and the seven myths of human annotation. *AI Magazine* 36(1), 15–24. https://doi.org/10.1609/aimag.v36i1.2564
- Davani, A. M., Díaz, M. & Prabhakaran, V. (2022). Dealing with disagreements: looking beyond the majority vote in subjective annotations. *Transactions of the ACL* 10, 92–110. https://doi.org/10.1162/tacl_a_00449

## Data

- **P45.** Nordling, E. (2026). *Post45 Data Collective Tabular Data Style Guide.* Post45 Data Collective, 11 May 2026. https://data.post45.org/style-guide.html (checked 11 December 2026; no licence stated). Conventions for tabular humanities data: file formats and UTF-8, one value per cell, column names, unique row IDs, markers for missing values, identifiers from external authorities, ISO formats for dates and languages, rights statements, and categories ascribed to people. Written for submissions to the Post45 Data Collective, and meant as a general reference.

## Tools and services

Checked on 10 December 2026; these change often, so check again before relying on them.

- Claude Code documentation, https://code.claude.com/docs (skills, settings, sandbox; version 2.1.341).
- Codex documentation, https://developers.openai.com/codex (skills, AGENTS.md, configuration, permissions; CLI 0.175.0).
- OpenCode documentation, https://opencode.ai/docs (version 2.4.6).
- University of Groningen, Hábrók documentation, https://wiki.hpc.rug.nl/habrok/
- reproai, https://github.com/reproai/reproai (MIT).
- OpenRefine, https://openrefine.org, for cleaning tables and clustering variant spellings; BookReconciler, https://data.post45.org/our-tools, an OpenRefine extension from the Post45 Data Collective that adds identifiers (Library of Congress, VIAF, Wikidata, HathiTrust, OCLC, ISBN) to records of books. Both checked on 11 December 2026 from their documentation, not tested with this template.
