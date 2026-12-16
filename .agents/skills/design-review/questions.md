# Question bank

This file holds 82 questions. The conceptual steps C1 to C6 come first, then two blocking questions (B1, B2), then the stages data (D), measurement and annotation (M), analysis plan (P), analysis (A), and reporting and release (R). The questions are worded for this template and do not quote the sources. The short names of the sources are spelled out in `sources.md`.

Each entry has:

- **Tags**: the kinds of study that the question applies to (all, experiment, corpus, survey, human-annotation, llm-annotation, models, personal-data, interpretive), and "inference" if it applies only when the study uses statistical inference. Skip a question whose tags do not match the project;
- **Depends on**: the questions to settle in an earlier round, if they are open (section 3 of SKILL.md);
- **Blocking** and **Cannot be undone later**, where they apply;
- **Ask**: the question;
- **Explain**: what its terms mean, often with an example. The researcher sees it with the question;
- **Enough when**: what makes an answer sufficient. This one is for you;
- **If left open**: what goes wrong in the results or in review if nobody answers it;
- **Source**.

"The Amsterdam example" is one invented project, used wherever an example helps. It tests the claim that the literature of a city follows its social geography, and asks: do novels set in Amsterdam published after 1990 place more of their action outside the canal belt (the ring of canals around the old centre) than novels from 1950–1990?

In the sources, Exp. is Experimentology, TW The Turing Way, P45 the Post45 Data Collective's style guide for tabular data, and WS1 and WS2 are the two worksheets in `worksheets.md`; "WS2, line 4" is the line with that number. "worksheets.md, section N" refers to the notes that follow them.

## Conceptual steps (stage: design)

### C1 Claim

#### C1.1 The claim and its source
Tags: all · Depends on: none
Ask: Which claim, or general hypothesis, does your project test? Give the author, the work and the page (if the claim is your own, give the work that it builds on), say who or what the claim is about, and note the words that limit it, such as "all", "tend to", "since 1990" or "in the Netherlands".
Explain: A claim is a statement, made by another author or by you, that could turn out to be wrong. "Amsterdam in the novel" is a topic; "the literature of a city follows its social geography" is a claim. The limiting words say how far the claim reaches: a single exception refutes a claim about all novels, but not a claim about most novels. Some fields call a claim a hypothesis. If your hypothesis is the specific result that you expect in your data, such as "novels published after 1990 have a larger share of scenes outside the canal belt than older novels", it belongs with the expected results (C6.1), and the claim is the general idea behind it.
Enough when: an author and a page are named or, for the researcher's own claim, the work that it builds on; and the scope of the claim is stated (who or what it covers). A specific hypothesis about the researcher's own data is not enough: say that its place is with the expected results, and ask for the general claim behind it as well as for the source.
If left open: your result has nothing to confirm or contradict, and readers see a topic where they expect a test.
Source: WS1, line 2 (the claim card); Exp. ch. 2, 2.2 on what makes a statement a hypothesis, https://experimentology.io/002-theories.html#how-do-we-test-theories

#### C1.2 What would make it false
Tags: all · Depends on: C1.1
Ask: What could you observe in your data that would count against the claim?
Explain: If every possible result fits the claim, finding one that fits tells you nothing about whether the claim is right. In the Amsterdam example, the claim would be in trouble if novels published after 1990 placed no more of their scenes outside the canal belt than older novels do.
Enough when: at least one observation is named that the project could make.
If left open: no result can count against the claim, so you cannot tell whether the data support it or only happen to fit it.
Source: WS1, line 2; Exp. ch. 2, 2.3 on tests where theories predict different results, https://experimentology.io/002-theories.html#designing-experiments-to-test-theory

#### C1.3 What it helps to understand
Tags: all · Depends on: none
Ask: Complete this sentence: "I study X, because I want to find out Y, so that we better understand Z." What is your Z?
Explain: X is what you look at. Y is what you do not know about it yet. Z is what other people would understand better once you have found out, and it lies beyond your own data: a theory, a debate or a practice. In the Amsterdam example, Z could be how fiction reflects the social differences within a city.
Enough when: Z names a theory, a debate or a practice beyond the data.
If left open: the paper reports findings without saying for whom they matter. With an empty Z you have a topic, and not yet a question.
Source: worksheets.md, section 4; Booth et al. 2016, ch. 3.

### C2 Question

#### C2.1 The question in one sentence
Tags: all · Depends on: C1.1
Ask: What is your research question, in one sentence of at most 25 words?
Explain: Write one question that ends in a question mark. The limit of 25 words makes you choose what the project is about; the details of the data and the method have their own questions later.
Enough when: one sentence ending in a question mark. Then check it, yourself, against the seven common problems (the tool as subject, a causal verb with descriptive data, a smuggled premise, an umbrella concept, an inventory without a claim, an unobservable object, sub-questions that do not add up; worksheets.md, section 3, explains each). Raise any you find in the next round, as a question about that problem, without rewording the research question.
If left open: nobody can say what belongs to the project, when it is finished, or how to judge whether it succeeded.
Source: WS1, line 3; Owens 2014; worksheets.md, section 3.

#### C2.2 The kind of question
Tags: all · Depends on: C2.1
Ask: Which of these seven kinds is your main question: describe, compare, associate or predict, explain, interpret, test a method, or model and build? What does that kind need from the design, and what will you not be able to conclude?
Explain: The verb usually shows the kind. To describe is to say what there is, where, or how much. To compare is to say how A differs from B. To associate or predict is to say whether X goes together with Y. To explain is to say what causes something. To interpret is to say what something means, or means to somebody. To test a method is to find out how well it works and where it fails. To model or build is to make a representation or a tool that serves a purpose. Each kind has a limit: a comparison, for example, shows that two groups differ and leaves open what caused the difference. If it helps you choose, ask me for the table of what each kind needs and cannot conclude (worksheets.md, section 5).
Enough when: one kind is named for the main question, with what it cannot conclude.
If left open: the conclusions go further than the design allows. Most often, data that only describe are used to claim that one thing causes another.
Source: WS1, line 6; worksheets.md, section 5.

#### C2.3 What the question takes for granted
Tags: all · Depends on: C2.1
Ask: What does your question assume to be true before you have looked? Mark each assumption as known (a source shows it), checkable (your own data can show it) or assumed (neither).
Explain: A question often contains a statement. "Why do novels about Amsterdam avoid the suburbs?" states that they avoid them. You may keep an assumption, as long as you and your readers know that it is one.
Enough when: the main assumption is named and marked.
If left open: an assumption appears in the paper as if it were a finding.
Source: WS1, line 5; Maxwell 2009, p. 15 (the smuggled premise, worksheets.md, section 3).

#### C2.4 Two answers
Tags: all · Depends on: C2.1
Ask: Give two different answers that your question could have, both worth knowing. Would the author of the claim, or of the work that it builds on, care which one is true?
Explain: A question is open when you do not know its answer yet and the possible answers lead to different conclusions. If any list of results would count as an answer, no answer can be wrong.
Enough when: two distinct answers are given.
If left open: whatever you find answers the question, so no result can surprise anyone.
Source: WS1, line 7.

#### C2.5 Theoretical, research and data question
Tags: all · Depends on: C2.1
Ask: Which larger, theoretical question does your research question help to answer? And what exactly will you ask of the data, as a count, a query or a prompt?
Explain: These are three levels of question that are easy to mix up. In the Amsterdam example, the theoretical question is whether the literature of a city follows its social geography. The research question is whether novels published after 1990 place more of their action outside the canal belt than novels from 1950–1990. The data question is what share of the scenes in each decade is set outside the canal belt. The answer to the data question is evidence about the research question, and it can mislead.
Enough when: a data question is stated that differs from the research question.
If left open: the data question takes the place of the research question, and the project gives an exact answer to a question nobody asked.
Source: worksheets.md, section 4; Maxwell 2009, p. 16.

#### C2.6 Sub-questions
Tags: all · Depends on: C2.1
Ask: Do you have sub-questions? If so, which step of the project does each belong to (defining a concept, measuring it, choosing the data, making the comparison), and would answering all of them answer the main question?
Explain: A sub-question is useful when it settles something that the main question needs. Three related topics under one heading do not add up to an answer, however well you treat each of them.
Enough when: each sub-question is linked to a step (concept, indicator, data or comparison), or there are none.
If left open: the sub-questions are answered and the main question is not, and the discussion section has to bridge the gap.
Source: worksheets.md, section 3.

#### C2.7 Why a computational method
Tags: corpus, interpretive · Depends on: C2.1
Ask: What would the computational method show that a careful reading of twenty items would not?
Explain: Reasons usually have to do with scale (a pattern that is visible only across many items), consistency (the same rule applied in the same way to every item) or measurement (a quantity that a reader cannot estimate).
Enough when: a property is named that needs scale, consistency or measurement.
If left open: reviewers ask why the method was needed, and the methods section has no answer.
Source: worksheets.md, section 5 (last paragraph).

### C3 Concepts

#### C3.1 Definitions
Tags: all · Depends on: C2.1
Ask: Which concepts are central to your question? For each one: whose definition do you use (author, page), what are the parts of that definition, and which meaning of the word do you leave out?
Explain: Most words have several meanings. The "setting" of a novel can be the place where the action happens, or it can include places that characters only remember or talk about. The parts of a definition are the conditions it sets or the aspects it names. When you take over one author's definition and say which meaning you leave out, readers know what you study.
Enough when: each central concept has an author and a page, and one meaning left out.
If left open: two well-informed readers would measure different things under the same name, and your critics would not know which definition to criticise.
Source: WS2, line 3; Adcock and Collier 2001, pp. 530–531.

#### C3.2 Why this definition
Tags: all · Depends on: C3.1
Ask: Why do you use this definition and not another one from the literature?
Explain: A good reason refers to the claim you test, to your question, or to how other studies use the term. "This is what the word really means" is not such a reason, because other authors use the same word for something else.
Enough when: the reason refers to the claim, the question or the literature, not to what the word "really" means.
If left open: the project falls into one of three traps: treating any definition as equally good, defending one as the true meaning of the word, or stopping at a definition of one sentence.
Source: Adcock and Collier 2001, p. 532.

#### C3.3 The concept that matters most
Tags: all · Depends on: C3.1
Ask: Which of your concepts would change the result most if you defined it differently?
Explain: A result depends on some definitions more than on others. In the Amsterdam example, it may matter a great deal whether places that characters only remember count as a setting, and very little where exactly the border of the canal belt runs. The concept you name here is the one to examine most closely when you test how stable the result is, and the one to discuss among the limitations.
Enough when: one concept is named.
If left open: the extra checks and the limitations section deal with a definition that hardly matters and miss the one that does.
Source: WS1, the note after line 9.

### C4 Indicators

#### C4.1 Unit
Tags: all · Depends on: C3.1
Ask: What is one case in your study: a word, a sentence, a scene, a post, a review, a respondent, a model output, an image, a record? Name one for each indicator.
Explain: An indicator is what you observe, count or label as a sign of the concept. The unit is the thing that receives one label or one score. In the Amsterdam example, the indicator is whether a scene is set outside the canal belt, and the unit is the scene.
Enough when: one unit is named for each indicator.
If left open: whatever script or tool you use ends up deciding what one case is, without you having chosen it, and counts from different steps of the project cannot be compared.
Source: WS2, line 4.

#### C4.2 Rule
Tags: all · Depends on: C3.1, C4.1
Ask: When does a case count as an instance of your concept? Write down the rule that decides it.
Explain: The rule turns your definition into a decision about one case. In the Amsterdam example it could read: "A scene is set outside the canal belt when most of its action happens at a place outside it, and the text names that place or makes it clear." Somebody who has never spoken to you should be able to apply the rule and reach the same decision as you.
Enough when: another person could apply the rule without asking you.
If left open: what counts depends on what the code, the annotators or the model happen to do, so you cannot report it and others cannot reproduce it.
Source: WS2, line 5; Pichler and Reiter 2022, p. 2.

#### C4.3 Three cases
Tags: all · Depends on: C4.2
Ask: Try the rule on three cases: one that clearly counts, one that clearly does not, and one that is hard to decide. What do you decide about the hard one, and why?
Explain: Hard cases show where the rule is incomplete. In the Amsterdam example, a hard case is a scene on a tram that leaves the canal belt halfway through. Deciding about it often adds a sentence to the rule.
Enough when: three cases, the hard one with a decision and a reason.
If left open: the rule has never met a borderline case, and every annotator or model decides such cases in its own way.
Source: WS2, line 6.

#### C4.4 Who applies the rule, and the check
Tags: all · Depends on: C4.2
Ask: Who or what will apply the rule: you, two annotators, a word list, a model, an LLM, a question in a survey, the structure of a database? How will you check the result?
Explain: A check gives a figure or a list of errors that you can report. Two annotators who label the same items show whether the rule is applied consistently. A sample that you check by hand, or cases whose answer you already know, show whether the labels are right. Two people can agree and both be wrong.
Enough when: who or what is named, and a check with a result that can be reported (agreement, a sample checked by hand, known cases).
If left open: nobody checks the measurement, and its errors end up in the results.
Source: WS2, line 7; worksheets.md, section 7; Bamman et al. 2024.

#### C4.5 Too much and too little
Tags: all · Depends on: C4.2
Ask: Which cases does the rule count although they do not belong, and which does it miss although they do? Give one of each. Is the problem in the rule or in the definition?
Explain: If the rule does not do what your definition says, the measurement is at fault, and you can repair the rule. If the rule follows the definition and the outcome still seems wrong, the concept is at fault, and you have to go back to the definition. In the Amsterdam example, a rule that looks for street names misses a scene whose place is clear but not named: that is a problem of measurement.
Enough when: one case of each, marked as a problem of the measurement or of the concept.
If left open: a reviewer finds the counterexample before you do.
Source: WS2, lines 12–13; Adcock and Collier 2001, p. 533.

#### C4.6 Six criteria for a good measurement
Tags: all · Depends on: C4.2
Ask: Six criteria help to judge a way of measuring a concept: generalisability, explicitness, validity, reliability, interpretability and implementability. Which of them matter most in your project? For each of those, how will you show that you meet it?
Explain: Generalisability: it also works on texts or data that you did not use to develop it. Explicitness: it is described so exactly that others can repeat it. Validity: it measures what you say it measures. Reliability: it gives the same result for the same thing under different circumstances. Interpretability: you can see why a case received its label. Implementability: people with guidelines, or a program, can carry it out. For the first four, more is better; how much the last two matter depends on the goals of the project.
Enough when: interpretability and implementability are judged against the project's goals, and a check is named for validity and reliability.
If left open: you cannot compare your way of measuring with that of others, or defend it when somebody prefers another.
Source: Pichler and Reiter 2022, pp. 13–16.

#### C4.7 A measure to borrow
Tags: all · Depends on: C3.1
Ask: Has somebody already made a tested measure or an annotated dataset for this concept that you could reuse? If so, does it measure the concept as you define it?
Explain: Compare the definitions and not only the names: two studies of "setting" can mean different things by it.
Enough when: one is found and its definition is checked against yours, or the search is described.
If left open: you build something that exists already, or you reuse a dataset that measures another concept than yours.
Source: Pichler and Reiter 2022, p. 12; worksheets.md, section 6.

### C5 Data and comparison

#### C5.1 Where the data come from
Tags: all · Depends on: none
Ask: Where do your data come from? Who made them, when, and for what purpose?
Explain: Most data were made for another purpose than your research, and they carry the choices of the people who made them. A platform shows some posts more often than others, and an archive acquires some documents and not others.
Enough when: source, maker, date and original purpose are named.
If left open: choices that others made for their own purposes (a platform's ranking, an archive's acquisitions) affect your results without your noticing.
Source: WS2, line 8.

#### C5.2 The right to use them
Tags: all · Depends on: C5.1
Ask: Are you allowed to use these data for this project? What is the basis: a licence, the terms of the platform or archive, the consent of the people in the data, or an exception in the law?
Explain: That you can download something does not mean that you may use it for research or pass it on. Look for the document that says what is allowed, and check that it covers what you plan to do. Copyright law can have exceptions for research. Ask your library, or the data steward (the person at your institution who advises on research data), whether one applies to you and whether it lets you share the data.
Enough when: a licence or terms are named, or consent or a legal exception that covers this use.
If left open: you may have to withdraw the data, and you cannot share them when you publish.
Source: WS2, line 8; TW, licensing data, https://book.the-turing-way.org/reproducible-research/licensing/licensing-data

#### C5.3 Who or what is missing
Tags: all · Depends on: C5.1
Ask: Which people, texts or other items are missing from the data? Whose point of view does the selection reflect, including your own?
Explain: Every collection leaves something out, such as people who do not use a platform, or books that nobody digitised. Your own position matters too: the languages you read and the sources you know influence what you include.
Enough when: at least one missing group or kind of document is named.
If left open: you draw conclusions about people or texts that the data do not cover.
Source: WS2, line 8; TW, positionality, https://book.the-turing-way.org/ethical-research/self-reflection/sr-positionality

#### C5.4 Compared with what
Tags: all · Depends on: C2.2
Ask: What will you compare your result with: another group, another period, or a baseline (the value you would expect if nothing special were going on)? Why is that a fair comparison?
Explain: A number on its own says little. In the Amsterdam example, the share of scenes outside the canal belt after 1990 means something next to the share in 1950–1990. The comparison is fair when the two groups are alike in the other respects that could affect the result.
Enough when: a comparison is named, with one reason why it is comparable.
If left open: there is nothing to tell you whether a number is high or low, or the difference you find comes from the comparison you happened to choose.
Source: WS2, line 9.

### C6 Expected results

#### C6.1 What you expect to see
Tags: all · Depends on: C1.2, C4.2
Ask: Complete these three sentences: "If the claim holds, I see …", "If the claim fails, I see …" and "I cannot decide if …".
Explain: Write them in terms of what you will measure, before you see any result. If you work with specific hypotheses or predictions, the first sentence is the place for them. "I see a larger share of scenes outside the canal belt after 1990" can be checked; "I see that the city matters" cannot. The third sentence describes a result that would leave the question open, such as a very small difference.
Enough when: all three are completed, in terms of the indicators. If the researcher has already given a specific hypothesis, for example under C1.1, show it with the question, in their own words from notes/decisions.md.
If left open: any result can be read as support for the claim, because what counts as support is decided after seeing the data.
Source: WS2, line 10.

#### C6.2 A hard case for the reading
Tags: interpretive · Depends on: C2.2
Ask: Which passage or case would be hard to fit into your reading?
Explain: An interpretation has to deal with the cases that resist it as well as with those that suit it. This question asks for one that resists.
Enough when: one is named.
If left open: the reading rests only on cases that were chosen because they fit it.
Source: Erlin et al. 2021, p. 85 (on Pascale Casanova, whose evidence includes only writers who fit her thesis).

#### C6.3 How you might be wrong
Tags: all · Depends on: C6.1
Ask: How might you be wrong? What in the data, in the indicator or in the method could produce the result you expect even if the claim were false?
Explain: A result of that kind is called an artefact: it comes from the way you worked and not from the thing you study. In the Amsterdam example, newer novels might name their streets more often, so that the rule recognises more scenes outside the canal belt although there are no more of them.
Enough when: at least one concrete way is named.
If left open: you write about such problems afterwards, as limitations, and never run the checks that would have found them.
Source: WS2, line 11; Maxwell 2009, pp. 4–5.

#### C6.4 Rival explanations
Tags: all · Depends on: C6.1
Ask: Suppose you find what you expect. What else could explain it, apart from the claim?
Explain: C6.3 asks about results that come from the way you worked. Here the result is real, but it has another cause. In the Amsterdam example, there may be more scenes outside the canal belt because more of the newer novels are crime novels, and not because novelists see the city differently.
Enough when: one rival explanation is named, with whether the design rules it out.
If left open: a reviewer raises the other explanation when it is too late to rule it out.
Source: WS2, line 14.

## Blocking questions

These two offer no "don't ask me again". "Skip for now" means that the step that needs the answer waits.

#### B1 AI services
Tags: all · Depends on: C5.2 · Blocking · Cannot be undone later
Ask: For each dataset: may it go to an AI service, and to which? Choose none, local only (a model on your own computer, or on a server that your project has approved), institutional agreement (a service your institution has a contract with) or any. What is the basis: the licence, the consent of the people in the data, or your institution's rules?
Explain: An AI service receives everything that you type into it or that it opens for you. That includes the agent asking you this question: the model behind it sees every file it opens. Your answer is recorded in data/README.md, the list of your datasets, which also has a table of approved servers.
Enough when: "AI services allowed" in data/README.md is filled in for every dataset, with the basis in notes/decisions.md.
If left open: data may go where they are not allowed to go. That can break a licence, a promise to the people in the data, or the law, and it cannot be undone.
Source: TW, personal data, https://book.the-turing-way.org/reproducible-research/rdm/rdm-personal ; TW, ethics committees, https://book.the-turing-way.org/ethical-research/ethics-committees

#### B2 Held-out data
Tags: models, llm-annotation, human-annotation, inference · Depends on: C4.4 · Blocking · Cannot be undone later
Ask: Which part of the data will you set aside now, to evaluate the method with later? Where is it kept, who may look at it, and when will it be used?
Explain: These are called held-out data, or a test set. They play no part in writing the rules, choosing examples or improving a prompt. If you adjust a prompt until it does well on certain texts, its score on those same texts does not tell you how it will do on new ones.
Enough when: a split or sample is named, with where it is stored and the rule for its use.
If left open: the method is adjusted to the same data that are used to judge it, so the results look better than they are. Data that you have already looked at can no longer serve as a test.
Source: TW, validation and generalisability, https://book.the-turing-way.org/project-design/risks-of-bias/validation-generalisability ; ellf templates, https://ellf.ai/docs/templates (two of these annotation workflows score a model on items that people labelled and that were kept apart).

## Data and sampling (stage: data)

#### D1 Population and selection
Tags: corpus, survey, experiment · Depends on: C1.1, C5.1
Ask: Which larger group do your texts, posts or respondents stand for? How did you select them, step by step (platform or collection, language, period, search terms)?
Explain: The larger group is called the population: it is what your conclusions are about, for example all novels set in Amsterdam published since 1950. Your data are usually a part of it, and the way that part was chosen decides how far the conclusions reach. Novels taken from the digital collection of one library stand, first of all, for that collection.
Enough when: a population is named and the selection is described step by step.
If left open: results from data that happened to be easy to collect (a convenience sample) are presented as true of a population that the data do not represent.
Source: Exp. ch. 10, 10.1 and 10.2, https://experimentology.io/010-sampling.html#sampling-theory

#### D2 A pattern created by the selection
Tags: corpus, survey · Depends on: D1
Ask: Could the way you selected the data have created the relationship you study? This can happen when both of the things you relate to each other affect whether an item is selected.
Explain: Suppose a collection accepts a novel if it won a prize or if it sold well. Every novel in it without a prize must then have sold well. In this collection, novels with a prize will on average have sold less than novels without one, even if prizes and sales have nothing to do with each other among all novels. This is called collider bias.
Enough when: each selection step is checked against both variables.
If left open: you find a relationship that exists only among the items you selected.
Source: Exp. ch. 10, 10.3.1, https://experimentology.io/010-sampling.html#collider-bias

#### D3 Losses along the way
Tags: all · Depends on: D1
Ask: What gets lost between collecting the data and analysing them (deleted posts, scans that the software could not read, people who did not answer, items without a label)? How much is lost at each step, and could the losses be related to what you measure?
Explain: If losses are spread evenly, you have fewer data. If they affect one kind of item more than another, the result changes too: when text recognition fails mostly on older books, the older period is represented only by the books that were printed well.
Enough when: losses are counted at each step, with a judgement on whether they relate to the outcome.
If left open: uneven losses bias the results, even in an experiment that assigned people to conditions at random.
Source: Exp. ch. 10, 10.3.2, https://experimentology.io/010-sampling.html#attrition-bias ; TW, missing data, https://book.the-turing-way.org/project-design/missing-data/missing-data-structures

#### D4 Other differences between the groups
Tags: corpus, survey, experiment, inference · Depends on: C5.4
Ask: Apart from what you are interested in, how do the groups you compare differ (source, date, length, genre, language, author)? For each difference: did you choose the items so that the groups are alike, will the analysis take it into account, or will you only report it?
Explain: Such a difference is called a confound. When two things differ between the groups at the same time, you cannot tell which of them explains the result. In the Amsterdam example, if the newer novels are also longer and more often crime novels, the period is not the only thing that differs.
Enough when: the differences are listed, each with how it is matched, controlled or reported.
If left open: the difference you find may come from something you did not measure.
Source: Exp. ch. 9, 9.2.1, https://experimentology.io/009-design.html#internal-validity-threats-confounding ; TW, confounding variables, https://book.the-turing-way.org/project-design/risks-of-bias/confounding-variables

#### D5 Texts, prompts or stimuli as a sample
Tags: corpus, experiment, llm-annotation, models, inference · Depends on: C4.1
Ask: Are the texts, prompts or stimuli you use a selection from a larger kind? If so, how many are there, and how will you find out whether the result holds for others of that kind?
Explain: If you test a claim about novels on twenty novels, those novels are a sample, just as respondents are, and twenty other novels might give another result. There are three usual ways to deal with this: using enough items, repeating the study with new items, and using a statistical model that estimates how much the items differ from one another (item effects).
Enough when: the number of items is stated, with how variation between items enters the analysis.
If left open: the result holds for these particular items, while the paper claims it for all items of their kind.
Source: Exp. ch. 9, 9.1.4, https://experimentology.io/009-design.html#repeated-measures-and-experimental-items (the book discusses stimuli; this template extends it to texts and prompts).

#### D6 Missing values
Tags: corpus, survey, inference · Depends on: D1
Ask: Which values are missing from your data, and how many in each variable? Could a value be missing because of what it is? How do you mark the gaps?
Explain: There are three cases. A value is missing completely at random when the gap has nothing to do with the data, for example because a page was lost. It is missing at random when something else that you recorded explains the gap, for example when older books more often lack the name of a publisher. It is missing not at random when the value itself is the reason, for example when people with a low income leave the question about income empty. An empty cell does not show why it is empty, so use a different mark for unknown, not applicable and not recorded.
Enough when: counts per variable and the likely mechanism (completely at random, at random, not at random), and how each kind of gap is marked in the data: unknown, not applicable, not recorded.
If left open: if you leave out the incomplete cases and the gaps are not completely random, the analysis answers a question about another group than the one you meant to study.
Source: TW, missing data, https://book.the-turing-way.org/project-design/missing-data/missing-data-structures ; P45, "Missing & Unknown Values", https://data.post45.org/style-guide.html (an empty cell, NA and NaN are read as the same missing value by most tools)

#### D7 Personal data
Tags: personal-data · Depends on: C5.1
Ask: Could somebody identify living people from your data, directly or by combining details? Which of those details can you leave out, replace with a code while you keep the key somewhere else, or delete by a set date?
Explain: A name identifies a person directly. A combination of details such as age, education, job and place can identify somebody too. Replacing names with codes is called pseudonymising. It lowers the risk, but whoever has the key, or enough other details, can still find out who the person is, so pseudonymised data are still personal data.
Enough when: the identifiers are listed, with what happens to each.
If left open: the project holds more personal data than it needs, which raises the risk for the people in them and may break data protection rules.
Source: TW, privacy strategies, https://book.the-turing-way.org/project-design/data-security/sdpm/data-privacy-strategies

#### D8 Consent and terms
Tags: personal-data, survey, experiment · Depends on: C5.2
Ask: Does the participants' consent, or the terms of the platform, cover each thing you plan to do with the data: using them in this project, sharing them at the end, and having an AI service process them? Could participants choose which of these they agree to?
Explain: People who agree to take part in a study have not necessarily agreed that their answers are shared or sent to an AI service. In a form with tiered consent, people decide about each use separately.
Enough when: the clause or form that covers each use is named.
If left open: when you want to publish, it turns out that the data cannot be shared or processed as you planned.
Source: TW, informed consent, https://book.the-turing-way.org/project-design/data-security/sdpm/informed ; Exp. ch. 12, 12.1, https://experimentology.io/012-collection.html#informed-consent-and-debriefing

#### D9 Ethics review
Tags: personal-data, experiment, survey · Depends on: D7
Ask: Does the project need approval from an ethics committee? If so, does the application cover these five areas: the project, the data and the method, consent, privacy and security, and the wider consequences?
Explain: Find this out before you collect any data. If you are not sure whether you need approval, ask the committee, and keep its answer even when it says that you do not.
Enough when: an approval reference, or the committee's decision that none is needed.
If left open: you may not be able to publish anything based on data that were collected without approval.
Source: TW, ethics committees, https://book.the-turing-way.org/ethical-research/ethics-committees ; Exp. ch. 4, 4.2.1, https://experimentology.io/004-ethics.html#institutional-review-boards

#### D10 What can be shared
Tags: all · Depends on: C5.2
Ask: For each dataset: under which licence or terms do you have it, what may you share at the end of the project, and how can others obtain what you may not share?
Explain: Others can check your work only if they can get the data, or know how to ask for them. For data that you may not pass on, say where you got them and what somebody has to do to get them too.
Enough when: for each dataset: shareable or not, and the route to the rest.
If left open: the files that go with the paper lack the data, and the statement about where the data are is written in a hurry.
Source: TW, licensing data, https://book.the-turing-way.org/reproducible-research/licensing/licensing-data ; TW, sharing data, https://book.the-turing-way.org/reproducible-research/rdm/rdm-sharing

#### D11 Possible harms (Data Hazards)
Tags: all · Depends on: C5.1
Ask: Which of the Data Hazards labels apply to your project? They include risk to privacy, reinforces existing biases, ranks or classifies people, lacks informed consent, and high environmental cost.
Explain: The Data Hazards project made a set of warning labels for work with data, which look like the labels on dangerous chemicals. A label that applies does not mean that you must stop; it names a risk, and you say what you do about it. The full list is at https://datahazards.com/labels.html.
Enough when: each label that applies is named, with one line on how it is handled.
If left open: reviewers, an ethics board or the people in the data raise a risk that you have not dealt with.
Source: Data Hazards, https://datahazards.com/labels.html ; TW, Data Hazards, https://book.the-turing-way.org/ethical-research/data-hazards

#### D12 Rights of the communities in the data
Tags: personal-data, corpus, survey · Depends on: C5.1
Ask: Do the data come from or describe a community, for example an Indigenous or marginalised one, that should have a say in how they are used?
Explain: Openly shared data can be used against the people they describe. The CARE principles were written for data about Indigenous peoples, so that the rights of the community count as well as the benefits of open data. The letters stand for collective benefit, authority to control, responsibility and ethics.
Enough when: yes, with how the community is involved; or no, with a reason.
If left open: data are shared or used against the interests of the people they describe.
Source: TW, CARE principles, https://book.the-turing-way.org/reproducible-research/rdm/rdm-care

#### D13 Standardise or keep as found
Tags: corpus, survey · Depends on: C5.1
Ask: Do your sources write the same person, place, institution or title in different ways? If so, will you use one standard form for the analysis, keep each form as the source has it, or keep both in separate columns?
Explain: One source may write "Den Haag" and another "The Hague". With one standard form you can count them as one place. With the form of the source, readers can see what the source says.
Enough when: for each such column, one of the three, and where the variant forms are recorded.
If left open: one person or place is counted as several because of its spellings, or standardising removes forms that readers of the sources need.
Source: P45, "Consider Use Cases" and "Names, Places, and IDs", https://data.post45.org/style-guide.html

#### D14 Edition, volume or work
Tags: corpus · Depends on: C4.1
Ask: When one row of your data stands for a book or another publication, what does it stand for: the work (the novel as such), one edition of it, or one scanned volume? Which identifier do you record, and which one do you take when several match?
Explain: The same novel can exist in many editions, and a library can have several scans of each. An ISBN identifies an edition. An ID from HathiTrust, a large online library of digitised books, identifies one scanned volume. Neither identifies the work.
Enough when: the unit, the identifier, and the rule for choosing when several match (every matching volume, or one chosen by edition or another stated criterion).
If left open: several editions or scans of one work are counted as several works, or the choice of a volume changes the text you analyse. Your dataset also cannot be linked to others.
Source: P45, "External Vocabularies & Authorities" (the note on HathiTrust IDs) and "ISBN/ISSN", https://data.post45.org/style-guide.html

## Measurement and annotation (stage: annotation)

#### M1 The quantity you want to know (estimand)
Tags: inference, corpus, survey, experiment · Depends on: C2.2, C4.2
Ask: What exactly is the quantity you want to know? Name the quantity, the population it is about, and the comparison.
Explain: This quantity is called the estimand. In the Amsterdam example it is the difference between two shares, for all novels set in Amsterdam: the share of scenes outside the canal belt in novels published after 1990, and the same share in novels from 1950–1990. Once you have written it down, you can judge whether a statistical test fits it.
Enough when: a quantity, a population and a comparison are named.
If left open: the analysis produces a number, and nobody can say what it is an estimate of.
Source: Exp. ch. 5, https://experimentology.io/005-estimation.html (opening).

#### M2 Evidence of validity
Tags: all · Depends on: C3.1, C4.2
Ask: How will you show that your measure captures the concept as you defined it?
Explain: A measure that does so is called valid. The evidence can be the results that earlier studies had with a measure you borrow, a comparison of what the indicator covers with each part of your definition, or agreement with another measure of the same concept.
Enough when: at least one kind of evidence is planned.
If left open: the measure gives consistent results about something other than your concept.
Source: Exp. ch. 8, 8.2, https://experimentology.io/008-measurement.html#validity ; Adcock and Collier 2001, pp. 536–539.

#### M3 Evidence that does not assume the claim
Tags: all · Depends on: M2
Ask: Does the evidence that your measure works depend on the claim you want to test? Or did you choose the measure because it gave the larger effect?
Explain: Suppose you trust a way of detecting scenes outside the canal belt because it finds more of them after 1990, as the claim predicts. If you then use it to show that there are more of them after 1990, you argue in a circle. The evidence has to come from somewhere else, such as scenes that people have labelled.
Enough when: the validation uses evidence that does not depend on the claim.
If left open: the result confirms the claim because the measure was built to confirm it.
Source: Exp. ch. 8, 8.2 and 8.4, https://experimentology.io/008-measurement.html#the-temptation-to-measure-lots-of-things

#### M4 Reliability
Tags: human-annotation, llm-annotation, survey · Depends on: C4.4
Ask: If the labelling were done again, how similar would the labels be? Say what you will compare (two annotators, several runs of a model, two moments in time), on how many items, and with which coefficient.
Explain: This is called reliability. A coefficient summarises in one number how similar the labels are. Which one fits depends on your labels and your annotators. Cohen's kappa is for two annotators who assign categories, and Krippendorff's alpha also works with more than two annotators and when some labels are missing; both allow for the agreement that you would get by chance. An intraclass correlation is for scores on a scale.
Enough when: who or what is compared, on how many items, and the coefficient.
If left open: reliability is not reported, or is reported with a coefficient that does not fit the labels.
Source: Exp. ch. 8, 8.1.2, https://experimentology.io/008-measurement.html#measuring-reliability ; the Perspectivist Data Manifesto (on agreement coefficients).

#### M5 Scoring fixed in advance
Tags: all · Depends on: C4.2 · Cannot be undone later
Ask: Have you fixed how labels, answers or counts become the values you analyse (thresholds, word lists, rules for combining items), and did you do so before seeing the outcome data? If you change it later, how will you report the change?
Explain: There are often several reasonable ways of scoring. If you choose one after seeing the results, it is easy to pick the one that gives the result you hoped for, even without meaning to. Trying several until a test is significant, that is, until it says that such a result would be rare if there were no effect, is called p-hacking. A dated note or a commit (a version saved in git) shows that the scoring came first.
Enough when: a date or commit by which the scoring is fixed.
If left open: scoring chosen after seeing the data looks like p-hacking, and can have the same effect.
Source: Exp. ch. 8, 8.2.2 and Table 8.2, https://experimentology.io/008-measurement.html#avoid-questionable-measurement-practices

#### M6 One correct label, or many views
Tags: human-annotation, llm-annotation · Depends on: C3.1, C4.2 · Cannot be undone later
Ask: Should the annotators apply your rule, so that each item has one correct label, or should they say how they see the item themselves? If two annotators disagree, is that an error to remove or part of what you study?
Explain: This choice is called the annotation paradigm. In prescriptive annotation, the guidelines decide which label is correct. In descriptive annotation, the perceptions of the annotators are the data. The two need different instructions, so one round of annotation cannot serve both purposes.
Enough when: one of the two is chosen, with the intended use of the labels. annotation-design asks the follow-up questions.
If left open: the dataset neither records a range of views nor applies one view consistently, and you cannot repair this after the annotation.
Source: Röttger et al. 2022, sections 1–3; the Perspectivist Data Manifesto.

#### M7 Agreement on the labels analysed
Tags: human-annotation, llm-annotation · Depends on: M4
Ask: Did you measure agreement on items like the ones you will analyse: the same kind of items, a similar mix of categories and the same kind of annotators? If not, what was different?
Explain: How high an agreement coefficient (the number that summarises agreement) comes out depends on how much the items differ from one another. The figure from a pilot with another mix of categories may therefore not hold for the main dataset.
Enough when: yes, or the differences are stated.
If left open: the agreement you report does not describe the labels you analyse.
Source: Exp. ch. 8, 8.1.2 (the box on reliability paradoxes), https://experimentology.io/008-measurement.html#measuring-reliability

#### M8 Rare categories
Tags: human-annotation, llm-annotation, models · Depends on: C4.2
Ask: Are there categories that are almost never used? What will you do about them when you measure agreement and performance?
Explain: If 95 of 100 posts are neutral, a model that calls every post neutral is right 95 times out of 100 and finds none of the others. Ways to deal with a rare category are to merge it with another, to collect more examples of it (oversampling), to report it separately, or to use a metric made for unbalanced classes.
Enough when: the label distribution of the pilot is checked, with a plan for rare labels (merge, oversample, report separately, a metric for unbalanced classes).
If left open: high accuracy or agreement on the common category hides failure on the rare one.
Source: TW, validation and generalisability, https://book.the-turing-way.org/project-design/risks-of-bias/validation-generalisability

#### M9 Crowd workers and AI tools
Tags: human-annotation, survey, experiment · Depends on: C4.4
Ask: If you recruit people online to annotate or to answer questions, how will you notice answers that were made with an AI tool or a script?
Explain: Possible checks are items with a known answer, the time that somebody spends on each item, and a comparison with a sample from people you trust.
Enough when: a check is named (check items, timing, comparison with a trusted sample).
If left open: some of the "human" labels come from a model. If you compare them with the labels of an LLM, the agreement looks higher than it is.
Source: Exp. ch. 12, 12.2.2, https://experimentology.io/012-collection.html#ensuring-good-experiences-for-online-participants

#### M10 Runs, models and prompts
Tags: llm-annotation · Depends on: C4.4, M6
Ask: How many times will the model label each item, how many models and which ones will you use, and how many prompts? How will you report the differences between them?
Explain: An LLM can give another label when you run it again, when you word the prompt differently, or when you use another model. Labelling the items several times shows how much your result depends on this. Open-weight models, which you can download and keep, can be run again later in the same version.
Enough when: the numbers of runs, models and prompts, and the summary of variation (for example the share of items on which all runs agree).
If left open: one run of one prompt looks like a measurement, while another prompt might have led to the opposite conclusion.
Source: Ocampo et al. 2026, section 3.2; Baumann et al. 2025.

#### M11 Human labels to validate the LLM
Tags: llm-annotation · Depends on: M10
Ask: How many items will people label, so that you can check the LLM's labels against theirs, and how will you choose those items? Will you also analyse a part of the data with human labels only, to see whether you reach the same result?
Explain: The labels made by people show how often the LLM is wrong, and on which kinds of item. How you choose the items matters, because a set of easy cases makes the LLM look better than it is.
Enough when: a number and a sampling rule, with a reason if it is less than full double annotation.
If left open: you do not know how many errors the LLM's labels contain. In the study by Baumann et al., an analysis of 100 human labels gave a false positive (an effect that is not there) in about 10% of the cases. With LLM labels alone, or mixed with human labels without a statistical correction, it was 30 to 38%.
Source: Baumann et al. 2025; Ocampo et al. 2026, section 5.2.

#### M12 Pilot
Tags: human-annotation, llm-annotation, survey, experiment · Depends on: C4.2
Ask: Will you try out the guidelines, the questionnaire or the instructions on a small number of cases before the full run? What result would make you change them?
Explain: Such a try-out is called a pilot. If you decide beforehand which result would make you revise, for example a level of agreement below a figure you set, the pilot can really lead to a change.
Enough when: a pilot size and a criterion for revising.
If left open: problems with the categories or the questions appear when most of the time and money has been spent.
Source: Exp. ch. 12, 12.3.1, https://experimentology.io/012-collection.html#conduct-effective-pilot-studies ; ellf documentation, https://ellf.ai/docs (develop the label scheme before scaling up), and the helpdesk-routing template, which settles the label scheme in a pilot.

#### M13 Categories ascribed to real people
Tags: corpus, survey, human-annotation, llm-annotation, personal-data · Depends on: C4.2, D7
Ask: Do your data say which gender, race, ethnicity or other identity real people have? If so, what is the evidence: what the person says about themselves, a scholarly source, or something else? What do you do when there is no evidence or the sources disagree?
Explain: Somebody's name or photograph does not tell you their identity, and a wrong label is attached to a real person. Decide beforehand which evidence counts, who looks for it, and what you record when there is none.
Enough when: the evidence that counts, the procedure (for example, two researchers each find a source independently and must agree, or the person is left unmarked), and how the limits will be reported.
If left open: people or an LLM guess the categories from names or photographs, and nobody can check the counts that rest on those guesses. Racial or ethnic origin is also a special category of personal data under the GDPR, the European data protection law.
Source: P45, "Categories", https://data.post45.org/style-guide.html (which describes that two-researcher procedure from Richard Jean So, *Redlining Culture*, 2020)

## Analysis plan (stage: plan)

#### P1 Data already seen
Tags: all · Depends on: C6.1 · Cannot be undone later
Ask: Which of your data have you already looked at? Which decisions about the analysis did you take before you saw the outcome data, that is, the values you want to explain or compare?
Explain: Once you have seen the outcome, it can influence your choices without your noticing. You may have seen part of the data, as long as you say so. A list with dates shows readers which decisions came first.
Enough when: each dataset is marked seen or not, and the decisions are dated.
If left open: decisions that were influenced by the data are presented as planned.
Source: Exp. ch. 11, 11.3 and Table 11.1, item 1, https://experimentology.io/011-prereg.html#how-to-preregister

#### P2 Forks in the pipeline
Tags: all · Depends on: C4.2
Ask: At which points of the work could you reasonably have made another choice (cleaning the texts, the model, the prompt, a threshold, which items to leave out, or the random seed, the number that fixes a program's random choices)? For each point: do you fix the choice now, or will you report the results for several options?
Explain: These points are called forks, because each choice leads along another path and possibly to another result. With ten forks of two options each there are already 1,024 possible analyses. Readers want to know whether you chose your path before or after you saw where it led.
Enough when: the forks are listed, each fixed or reported.
If left open: the analysis follows one path out of many, chosen after seeing where each of them leads.
Source: Exp. ch. 11, 11.1, https://experimentology.io/011-prereg.html#lost-in-a-garden-of-forking-paths ; Exp. ch. 7, 7.4.3, https://experimentology.io/007-models.html#robustness-checks-and-the-multiverse ; Baumann et al. 2025.

#### P3 Sample size and stopping
Tags: inference, survey, experiment, human-annotation · Depends on: M1 · Cannot be undone later
Ask: How many items or participants will you use, and why is that enough? What decides when you stop collecting or annotating?
Explain: There are several accepted reasons. The number gives you a good chance of detecting an effect of the size you expect, if there is one (this chance is called power), or of the smallest size that would matter to you. Or it gives an estimate that is precise enough for your purpose. Or it is what your time and money allow. Fix the rule for stopping in advance. If you go on collecting and testing until a test says that there is an effect, you are likely to reach that point even when there is none.
Enough when: one of the rules in Experimentology's Table 10.1, with numbers.
If left open: stopping as soon as a test is significant leads to more false positives, that is, effects that are not there.
Source: Exp. ch. 10, 10.4 and Table 10.1, https://experimentology.io/010-sampling.html#sample-size-planning

#### P4 Model and clustered observations
Tags: inference · Depends on: M1
Ask: Which statistical model or test will you use? Which observations belong together because they come from the same text, author, annotator, prompt or model run, and how does the model take that into account?
Explain: Two scenes from one novel resemble each other more than two scenes from different novels. A hundred scenes from one novel therefore tell you less about novels than a hundred scenes from a hundred novels. Observations that belong together in this way are called clustered. One common solution is a model with random effects, which estimates how much the novels differ from one another. If you do not know yet which model fits, say so; you can skip the question and ask somebody who knows statistics.
Enough when: the model is named, and each cluster with its treatment (random effects or another correction).
If left open: the analysis treats related observations as independent. The confidence intervals (the range of values for the quantity you estimate that are plausible given your data) then come out too narrow, and you look more certain than you can be.
Source: Exp. ch. 7, 7.3 and 7.4.1, https://experimentology.io/007-models.html#modeling-rules-of-thumb

#### P5 Showing that there is no difference
Tags: inference · Depends on: C6.1
Ask: If you expect to find no difference, how will you show that there is none?
Explain: A test that is not significant does not show that two groups are the same; perhaps the study was too small to detect the difference. You need a method that can give evidence for "no difference". One that Experimentology discusses is the Bayes factor, which compares how well two hypotheses account for the data, here "there is a difference" and "there is none".
Enough when: a method that can give evidence for no difference is named.
If left open: the paper claims that there is no difference on the basis of a test that cannot show this.
Source: Exp. ch. 6, 6.4.1 and 6.3.1, https://experimentology.io/006-inference.html#problems-with-the-interpretation-of-p-values

#### P6 Many tests
Tags: inference · Depends on: P2
Ask: How many outcomes will you look at, and how many tests will you run? How will you deal with that number: by naming one main outcome in advance, or by correcting for the number of tests?
Explain: A test is called significant when a result like yours would be rare if there were no effect. "Rare" usually means a probability (p-value) below 0.05, so when there is nothing to find, about one test in twenty still comes out significant. A correction for the number of tests makes that threshold stricter when you run more of them.
Enough when: a count, and a primary outcome or a correction.
If left open: some of your many tests are significant by chance alone, and the paper reports them as findings.
Source: Exp. ch. 6, 6.4.1, https://experimentology.io/006-inference.html#problems-with-the-interpretation-of-p-values

#### P7 Exclusions
Tags: all · Depends on: D3
Ask: Which items, texts or participants will you leave out of the analysis, and by which rule? Is the rule fixed before the analysis?
Explain: A rule says exactly what is left out and why, for example "novels of fewer than 10,000 words, because they have too few scenes". Write one for each reason you have to exclude something.
Enough when: one rule per exclusion.
If left open: leaving items out after seeing the results changes those results, and looks like p-hacking: trying things until a test shows the effect you hoped for.
Source: Exp. ch. 11, Table 11.1, item 6, https://experimentology.io/011-prereg.html#how-to-preregister

#### P8 Metrics and validation
Tags: models, llm-annotation · Depends on: B2, C4.4
Ask: How will you measure how well the model works? Say on which data you test it, with which metrics, and which simple method it has to beat (the baseline).
Explain: The test data must be data that you did not use to build or adjust the model. If some categories are much rarer than others, accuracy can be high for a model that always predicts the most common category. Precision and recall for each category show the difference. Precision is the share of the items labelled X that really are X, and recall is the share of the real X items that the model found.
Enough when: the split or scheme, the metrics and the baseline are named. If the categories are unbalanced, at least one metric takes that into account.
If left open: a model that always predicts the most common category looks accurate.
Source: TW, validation and generalisability, https://book.the-turing-way.org/project-design/risks-of-bias/validation-generalisability

#### P9 Models and prompts fixed in advance
Tags: llm-annotation · Depends on: M10 · Cannot be undone later
Ask: Does the analysis plan fix which LLM and which prompt you will use, and how you choose them? Or will you report the results for several models and prompts?
Explain: Different models and prompts label the same items differently, and the differences can be large enough to change the conclusion. The plan should therefore rule out that you pick the combination with the result you like best.
Enough when: one or the other is stated.
If left open: if you choose the model and the prompt after seeing the results, almost any conclusion is possible.
Source: Baumann et al. 2025.

#### P10 Preregistration and deviations
Tags: all · Depends on: P1
Ask: Will you put the plan in a public registry before the analysis (preregistration), and in which one? How will you report what you did differently from the plan?
Explain: A registry is a website that stores your plan with its date, so that readers can compare it with what you did. The Open Science Framework (https://osf.io) is one. You may still change the plan, as long as you report the change and the reason.
Enough when: a registry, or "not preregistered" with a reason, and the deviations table in notes/analysis-plan.md.
If left open: readers cannot tell which analyses you planned and which you thought of after seeing the data.
Source: Exp. ch. 11, 11.3, https://experimentology.io/011-prereg.html#how-to-preregister

## Analysis (stage: analysis)

#### A1 Uncertainty and units
Tags: inference · Depends on: M1
Ask: Does every estimate come with its uncertainty, such as a confidence interval? Is it given in units that readers can interpret, such as scenes or points on a scale?
Explain: A confidence interval is the range of values for the quantity you estimate that are plausible given your data. An invented example: "12 more scenes per 100 are set outside the canal belt (95% confidence interval: 5 to 19)" tells readers how large the difference is and how precisely you know it. "p < 0.05" tells them neither.
Enough when: yes, for each estimate reported.
If left open: readers cannot judge how large an effect is or how precisely you know it.
Source: Exp. ch. 5, 5.2.3, https://experimentology.io/005-estimation.html#pros-and-cons-of-standardizing-effect-sizes ; Exp. ch. 6, 6.5, https://experimentology.io/006-inference.html#computing-precision

#### A2 Population or sample
Tags: corpus, inference · Depends on: D1
Ask: Do your data contain every item that your claim is about, or only some of them? In either case, what do the confidence intervals or p-values that you report stand for?
Explain: A confidence interval (the range of values for the quantity you estimate that are plausible given your data) usually describes how much the result could vary if you drew another sample from the same population. If you have every item, for example all novels of one author, there is no other sample to draw, and you have to say what the interval means.
Enough when: one or the other, with the uncertainty explained accordingly.
If left open: the paper reports p-values and intervals, and nobody can say which population they refer to.
Source: Exp. ch. 10, 10.1, https://experimentology.io/010-sampling.html#sampling-theory (the book discusses participants; this template extends it to corpora).

#### A3 Analyses run
Tags: all · Depends on: P2
Ask: How many analyses did you run, including those that found nothing? Have you written down each one that you had not planned?
Explain: Analyses that you had not planned are called exploratory. If readers see only the analyses that found something, they cannot judge how easily the result could have come about by chance. The place to write them down is the decision log, notes/decisions.md.
Enough when: a count that matches the log (notes/decisions.md and the runs).
If left open: the reported results are a selection, and readers cannot tell.
Source: Exp. ch. 11, 11.1; Exp. ch. 14, 14.4.1, https://experimentology.io/014-writing.html#responsible-disclosure-and-interpretation

#### A4 Raw data first
Tags: all · Depends on: C4.1
Ask: Did you plot the raw data before running any test? Did you count how many observations each text or person contributes, and is that the number you expected?
Explain: A plot of the individual values shows what an average hides: duplicates, impossible values, one text that supplies half of the data. If you count the observations per text or person, you notice when the code has dropped or repeated some.
Enough when: the plots exist and the counts per unit are checked.
If left open: outliers, duplicates and errors in the code go into the tests.
Source: Exp. ch. 15, 15.1.3 and 15.2.2, https://experimentology.io/015-viz.html#principle-3-show-the-data

#### A5 Counting at the level of the claim
Tags: inference · Depends on: C4.1, P4
Ask: Is the analysis done at the level that your claim is about? A claim about texts needs texts as the cases, not words, and a claim about authors needs authors, not texts. The alternative is a statistical model that takes into account which words belong to which text or author.
Explain: If ten authors together wrote 100,000 words, you have 100,000 words but only ten authors. An analysis that counts every word as separate evidence makes a claim about authors look much better supported than it is.
Enough when: yes, or the mismatch is handled in the model.
If left open: thousands of words from a few authors look like strong evidence about authors.
Source: Exp. ch. 15, 15.1.3, https://experimentology.io/015-viz.html#principle-3-show-the-data ; Exp. ch. 7, 7.3.

#### A6 Robustness
Tags: all · Depends on: P2
Ask: Does the result stay the same when you make other reasonable choices, such as another threshold, prompt, model or way of cleaning the texts?
Explain: This is called a robustness check: you repeat the analysis with one choice changed. If the result changes too, report that, because readers then know what the result depends on.
Enough when: the alternatives are named and run, or there is a reason not to.
If left open: the result may depend on a single choice, and a reviewer may ask what happens without it.
Source: Exp. ch. 7, 7.4.3, https://experimentology.io/007-models.html#robustness-checks-and-the-multiverse

#### A7 Null results
Tags: all · Depends on: C6.1
Ask: If you had found nothing, or the opposite of what you expected, would you report it in the same way? Where?
Explain: A result that shows no effect is called a null result. Such results often stay unpublished, and readers then get too positive a picture of what is known.
Enough when: yes, with where it would be reported.
If left open: what you report depends on what you found.
Source: Exp. ch. 4, 4.3, https://experimentology.io/004-ethics.html#ethical-responsibilities-in-analysis-and-reporting

#### A8 Results near the threshold
Tags: llm-annotation, inference · Depends on: M10
Ask: Which results are only just significant, or only just not? Have you checked them against labels made by people, or with other models and prompts?
Explain: A result is usually called significant when its p-value is below 0.05. The p-value is the probability of a result at least as large as yours if there were no effect. A p-value close to 0.05 can move to the other side when only a few labels change, and LLM labels do change from one model or prompt to another.
Enough when: a check is named.
If left open: results near the threshold are the ones most often reversed by another model or prompt.
Source: Baumann et al. 2025.

## Reporting and release (stage: report)

#### R1 Planned and exploratory apart
Tags: all · Depends on: P10
Ask: Does the paper say for each result whether you planned the analysis in advance or thought of it after seeing the data?
Explain: A planned analysis tests an expectation. An analysis that you thought of later (exploratory) suggests an idea that still has to be tested on other data. Labels or separate subheadings are enough to keep the two apart.
Enough when: labels or subheadings mark them.
If left open: readers take exploratory findings as confirmed.
Source: Exp. ch. 14, 14.4.1, https://experimentology.io/014-writing.html#responsible-disclosure-and-interpretation

#### R2 Claims and generality
Tags: all · Depends on: C1.1
Ask: Does the abstract claim no more than the limitations section allows? Does the paper say for which populations, materials and settings the result should hold?
Explain: Read the abstract and the limitations side by side, and look for conditions that the abstract leaves out. A result about Dutch novels set in one city, for example, should not turn into a result about "literature".
Enough when: the abstract is checked against the limitations, and a statement on generality exists.
If left open: reviewers notice that the paper claims too much.
Source: Exp. ch. 14, 14.4.1, https://experimentology.io/014-writing.html#responsible-disclosure-and-interpretation

#### R3 Licences
Tags: all · Depends on: D10
Ask: Under which licence do you release each thing you publish: the code, each dataset, any model weights?
Explain: A licence tells others what they may do with your work. If there is none, they can read it but have no legal permission to reuse it. Code, data and models usually need different licences. Model weights are the numbers that make up a trained model. Data that you got from others keep the licence they came with.
Enough when: one licence per output.
If left open: others cannot legally reuse what you publish.
Source: TW, licensing data, https://book.the-turing-way.org/reproducible-research/licensing/licensing-data ; TW, licensing machine learning, https://book.the-turing-way.org/reproducible-research/licensing/licensing-ml

#### R4 Deposit and data availability
Tags: all · Depends on: D10
Ask: In which repository will you deposit the data, so that they get a DOI? What will the data availability statement in the paper say?
Explain: A DOI is a permanent identifier that a repository such as Zenodo gives to the files you deposit, so others can still find the data when your website or account is gone. The data availability statement is the paragraph of the paper that says where the data are and how to get the parts that you cannot share.
Enough when: the repository is named and the statement is drafted.
If left open: data "available on request" are in practice rarely made available.
Source: TW, sharing data, https://book.the-turing-way.org/reproducible-research/rdm/rdm-sharing ; Exp. ch. 3, 3.1, https://experimentology.io/003-replication.html#reproducibility

#### R5 The version cited
Tags: all · Depends on: R4
Ask: Which version of the code and the data will the paper cite, with which DOI? Is there a CITATION.cff file?
Explain: Code and data often change after a paper appears. A version DOI points to one version and never changes, so readers find the files that produced your results. CITATION.cff is a small file in the repository that tells people and software how to cite it.
Enough when: a release with a version DOI is planned.
If left open: the paper points to a repository that keeps changing.
Source: TW, versioning, https://book.the-turing-way.org/communication/citable/citable-versioning ; TW, CITATION.cff, https://book.the-turing-way.org/communication/citable/citable-cff

#### R6 Contributions
Tags: all · Depends on: none
Ask: Who did what in the project, and do all authors agree on it?
Explain: CRediT is a standard list of the roles that people can have in a study, such as conceptualisation, data curation, software and writing.
Enough when: the roles are listed.
If left open: authors disagree about authorship when the paper is nearly finished.
Source: Exp. ch. 14, 14.4.4, https://experimentology.io/014-writing.html#responsible-authorship-practices

#### R7 Documentation of a released dataset
Tags: corpus, human-annotation, llm-annotation, models · Depends on: D10
Ask: If you release a dataset, is there a document that says who made it, how, from what, who annotated it, and with which guidelines?
Explain: Such a document is called a datasheet or a data statement. People who find the dataset later cannot ask you, and they need to know what it is suitable for.
Enough when: a draft datasheet exists.
If left open: others use the data for purposes that they are not suitable for.
Source: TW, data governance for machine learning, https://book.the-turing-way.org/project-design/data-security/data-governance/data-gov-ml ; Röttger et al. 2022, appendix B (an example of a data statement).
