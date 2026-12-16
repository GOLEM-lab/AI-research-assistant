# Worksheets and notes on the conceptual steps

This file has two worksheets from a lecture on research questions, given in the Digital Humanities master at the University of Groningen, and the notes that go with them. The conceptual questions of design-review (C1 to C6) follow the worksheets. Full references are in `sources.md`.

## 1. Worksheet 1: the question

The researcher fills in lines 1–3. A colleague, or the researcher a day later, fills in lines 4–7. The researcher then fills in lines 8–9.

1. My topic in one line
2. The claim my question depends on: who says it (author, page)? About whom or what? Limiting words (all, tend to, since, in …)? What would make it false?
3. My question, version 1 (at most 25 words, ending in a question mark)
4. Contestable words: underline in line 3 every word that two informed readers could define differently.
5. What does the question take for granted? Three lines, each marked **K** known (there is a source), **C** can be checked in the data, or **A** assumed.
6. Which kind of question is it (section 5)? Can the data support that kind? Does the question need a computational method?
7. Two different answers, A and B, both worth knowing. Would the author of the claim care which one is true?
8. My question, version 2 (at most 25 words)
9. What changed: the claim, the kind, a concept, the scope

Then underline in line 8 the concept where a different decision would most change the result.

## 2. Worksheet 2: from concept to design

Use one copy for each concept. The researcher fills in lines 1–11, a colleague lines 12–14, and the researcher line 15.

1. My question
2. The concept I work on
3. The definition I adopt (author, page; its parts; one meaning of the word that I leave out)
4. Unit: one case is a … (word, sentence, scene, post, review, respondent, model output, image, record)
5. Rule: it counts as an instance when …
6. Three cases: a clear yes, a clear no, a hard case with my decision
7. Who or what applies the rule, and how will I check it? (me, two annotators, a word list, a model, an LLM, a survey item, a data model)
8. Data: where from; may I use them; who or what is missing
9. Compared with what?
10. Results: claim holds, I see …; claim fails, I see …; I cannot decide if …
11. How might I be wrong?
12. What does the rule let in that does not belong? Give a case.
13. What does it leave out that belongs? Give a case.
14. What else could explain the expected result?

Each of 12–14 is marked **M** (about the measurement, lines 4–9) or **C** (about the concept, line 3).

15. One change I make now

`example-seneca.md` shows worksheet 2 filled in for a published study.

## 3. Seven common problems with research questions

| Pattern | Example | Why it stalls | Repair |
|---|---|---|---|
| The tool is the subject | How can LLMs / GIS / 3D models be used to study X? | Any working demo answers it. Maxwell describes a similar confusion between practical issues and research issues (p. 15). | Ask what is not known about X that the tool would let you see, or turn it into a method question with a standard of success. |
| Causal verb, descriptive data | Why is genre G the most popular on the platform? What is the impact of …? | Counts show that something is frequent, and they leave open what produces it. | Change the verb (compare, associate), or change the design (experiment, interviews, before/after with a comparison group). |
| Smuggled premise | What makes LLM stories flat? | It takes for granted that they are flat. Maxwell's example is teachers' "isolation" (p. 15). | Turn the premise into the first sub-question. |
| Umbrella concept | engagement, influence, depth, complexity, bias, toxicity | Two informed readers would measure different things. | Adopt one author's definition and name one meaning that you leave out. |
| Inventory without a claim | What are the characteristics / themes / trends of X? | Every list is an answer, so no result can surprise anyone. | Add an expectation, a dispute or a comparison. |
| Unobservable object | Does digitisation destroy the aura of a manuscript? | As worded, no observation could count against it. | Say what readers, curators or documents would show if it were true. |
| Sub-questions that do not add up | Three topics under one heading | Answering all of them does not answer the main question. | Derive the sub-questions from the steps of the chain: concept, indicator, data, comparison. |

## 4. The claim, and three levels of question

A three-part sentence, after Booth, Colomb and Williams: *I study X, because I want to find out Y, so that we better understand Z.* Z is the part that connects the project to a theory or a debate. If Z is empty, the project has a topic and not yet a question.

Keep three levels apart (Maxwell, p. 16):

- the theoretical question: does the literature of a city follow its social geography?
- the research question: do novels set in Amsterdam published after 1990 place more of their action outside the canal belt than novels from 1950–1990?
- the data question, which is put to the data, as queries, prompts or interview questions: in each decade, what share of scenes is set at a place outside the canal belt?

Maxwell's advice is to keep the research question about the phenomenon and to treat the data as fallible evidence for it. In practice the research question is easily replaced by the data question. (The Amsterdam example is invented. `questions.md` uses it in many explanations.)

## 5. Seven kinds of question

The verb usually shows which kind of question it is. Most projects combine two kinds; choose one for the main question and let the other be a sub-question.

| Kind | Typical wording | What the design needs | What you cannot conclude | Methods that fit |
|---|---|---|---|---|
| 1 Describe or identify | what, where, how much; is this a case of C; who wrote it | a clear unit and categories; knowledge of what the source leaves out | why; whether it holds elsewhere | metadata analysis, corpus queries, GIS, networks, attribution |
| 2 Compare | how does A differ from B | the same measure on both; a baseline for normal difference | what caused the difference | keyness, stylometry, image features, group statistics |
| 3 Associate or predict | is X related to Y; does X predict Y | two independently measured things; a theory that links them; confounds listed | that X produces Y | regression, network measures against attributes |
| 4 Explain | why; what is the effect of | variation you control or can argue around; rival explanations ruled out | more than the design rules out | experiment, before/after with a comparison group |
| 5 Interpret | what does X mean to; how do people understand | rich material; explicit reading or coding rules; attention to disagreement | how common it is, unless you count | annotation, interviews, close reading of samples chosen by a model |
| 6 Test a method | how well does M detect C in D, and where does it fail | reference annotations, a baseline, error analysis | anything about C in the world until M is shown to be valid | precision, recall, F1, error analysis |
| 7 Model or build | what representation of X serves purpose P, for whom | requirements drawn from scholarship; a use test | that users benefit, unless you test it | ontologies, editions, prototypes; competency questions, user tests |

To find out whether the question needs a computational method, ask what the method would show that a careful reading of twenty items would not.

## 6. From concept to indicator

Adcock and Collier (pp. 530–531) distinguish four levels:

1. the background concept: the meanings a word carries;
2. the systematised concept: the definition that one researcher or group adopts;
3. the indicator: any systematic procedure for scoring or classifying, qualitative ones included;
4. the scores.

The most common error is to go from the first level to the third without the second. The work also goes in the other direction: scores lead you to refine the indicators, and indicators lead you to modify the concept.

Keep two criticisms apart (p. 533): "the indicator does not capture the definition" is about measurement; "the definition is not what the word means" is about the concept.

They also describe three traps in choosing the systematised concept (p. 532): treating the choice as free, defending it as what the word "really" means, and stopping at a definition of one sentence.

For Pichler and Reiter (p. 2), to operationalise a concept is to develop the steps that assign instances to it unambiguously, so that they can be detected, counted or inspected. Deciding what counts as an instance comes before any counting. Their full procedure takes years for any but the most trivial concepts; the shortcuts they name are reusing an existing dataset after checking that it measures the same concept, or staying with manual annotation (p. 12).

## 7. When nothing is counted

The four levels still apply, but the last step is different.

| Project | What plays the part of the indicator | How it is checked |
|---|---|---|
| Annotation | guideline categories with examples | agreement between annotators, and an analysis of disagreements. In one shared task, eight teams wrote guidelines for the same concept and got very different results and reliabilities (Pichler and Reiter, p. 16) |
| Semantic model | classes and properties | competency questions; modelling a set of real cases that were not used to design it |
| Edition, interface, game | design requirements derived from a claim about use | a task-based user test against those requirements |
| User study | questionnaire scale or interview guide | a pilot; check whether a tested scale exists |
| Interpretation | explicit rules for selecting and reading passages | negative cases; a second reader on a sample |
| LLM or classifier as annotator | the prompt or the training labels | a sample annotated by hand first, a baseline, an analysis of errors (Bamman et al. 2024) |
