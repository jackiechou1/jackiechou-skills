# Listening Distractor Design & Paraphrase Bank v1.0

## Distractor mechanism catalogue

### 1. Self-correction (自我纠正)

**Definition**: Speaker says one answer, then corrects themselves.

**Signal words**:
- "actually, no..."
- "sorry, I mean..."
- "wait, that's wrong..."
- "no, I made a mistake..."
- "let me correct that..."
- "hang on, it's actually..."
- "I said X, but it should be Y"

**Implementation rules**:
- The WRONG answer comes first (listener may write it down)
- Correction signal must be clear but can be subtle in advanced levels
- At Foundation level: explicit correction ("No, sorry, I mean...")
- At Advanced level: subtle correction ("Well, having checked again, it seems it's...")
- Always leave 2-3 seconds between wrong answer and correction

**Example**:
```
"The meeting is at two thirty... oh wait, sorry, they moved it to quarter to three."
Wrong answer: 2:30  |  Correct answer: 2:45
```

---

### 2. Attractive-but-wrong (干扰项诱惑)

**Definition**: A plausible answer is mentioned but is NOT the answer to the question.

**Patterns**:
- Answer relates to a different question field
- Answer is about someone/something else
- Answer is a past/rejected/hypothetical option
- Answer is mentioned as negative ("we DON'T want X")

**Implementation rules**:
- Distractor MUST be semantically relevant to the question
- Distractor should appear within 5-10 seconds of the real answer
- At Foundation: distractor and answer are in different sentences
- At Advanced: distractor and answer in same sentence/turn

**Example**:
```
Q: What type of room does the customer book?
"I was looking at the single rooms online, but actually, do you have any twins available? ... Yes, perfect, I'll go with a twin."
Distractor: single  |  Correct: twin
```

---

### 3. Paraphrase gap (同义替换)

**Definition**: The question uses different words from what's said in the audio.

**Levels of paraphrase**:
| Level | Type | Example |
|-------|------|---------|
| Simple | Synonym | cheap → inexpensive |
| Medium | Phrase restructuring | "is not expensive" → affordable |
| Complex | Full sentence restructuring | "You won't have to pay much" → low cost |
| Abstract | Conceptual equivalence | "It won't break the bank" → budget-friendly |

**Implementation rules**:
- Every answer (not just distractors) should involve SOME paraphrase
- Question wording must NEVER appear verbatim in the audio
- Annotate every paraphrase in the annotated transcript

---

### 4. Number & spelling traps (数字/拼写陷阱)

**Number confusions**:
| Pair | Trap |
|------|------|
| 13 / 30 | -teen vs -ty (stress difference) |
| 14 / 40 | -teen vs -ty |
| 15 / 50 | -teen vs -ty |
| 16 / 60 | -teen vs -ty |
| 17 / 70 | -teen vs -ty |
| 18 / 80 | -teen vs -ty |
| 19 / 90 | -teen vs -ty |
| 0.5 / 5 | "point five" vs "five" |
| 100 / 1000 | "hundred" vs "thousand" |

**Spelling confusions**:
| Pair | Issue |
|------|-------|
| Gray / Grey | British vs American |
| -tion / -sion | extension, pension |
| double letters | accommodation, committee, necessary |
| silent letters | psychology, receipt, Wednesday |
| homophones | their/there, to/too/two, hear/here |
| similar sounds | b/v, l/r, s/th, f/v |

**Implementation rules**:
- S1 must have at least 3 number/spelling items
- Speaker should spell out names/addresses: "That's B-R-O-W-N-E, with an E"
- Include at least one where speaker corrects the spelling

---

### 5. Opinion shift (观点转变)

**Definition**: Speaker initially expresses one opinion, then changes it during the conversation.

**Signal words**:
- "I used to think that, but now..."
- "At first I thought... however..."
- "I've changed my mind about..."
- "I see your point, actually..."
- "Having thought about it more..."
- "I was wrong about that..."
- "Now that you mention it..."

**Implementation rules**:
- S3 must have at least 3 opinion shifts
- The shift must be genuine (not just considering both sides)
- Final position = correct answer
- Distinguish from polite hedging (which is NOT a shift)

**Example**:
```
Sarah: "I thought the questionnaire was really well-designed."
James: "Really? I found some of the questions quite leading."
Sarah: "Hmm, yes, now that you mention it, question five was a bit biased. Maybe it wasn't as good as I first thought."
Q: What does Sarah think about the questionnaire?
A: It had some problems.  (NOT: It was well-designed)
```

---

### 6. Speaker attribution (说话人归属)

**Definition**: Multiple speakers express different views; listener must identify WHO holds which opinion.

**Implementation rules**:
- Only in S3 (multi-speaker academic discussion)
- Speakers must be clearly identified (use names, not just A/B)
- Each speaker should have a consistent personality/viewpoint
- Test: "What does [NAME] think about X?" or matching format
- Trap: One speaker REPORTS another's view without agreeing

**Example**:
```
James: "My tutor suggested we use interviews instead of surveys."
Sarah: "That makes sense for qualitative data, but I still prefer the survey approach for our sample size."
Q: Who prefers using surveys?  → Sarah (NOT James/his tutor)
```

---

## Paraphrase bank (高频同义替换)

### Academic & General

| Question wording | Audio wording (alternatives) |
|-----------------|------------------------------|
| advantage | benefit, plus point, good thing about it, what's great is |
| disadvantage | drawback, downside, problem with, the issue is |
| reason | why, the thing is, what made them, the cause |
| result | outcome, consequence, what happened was, it led to |
| increase | go up, rise, grow, get bigger, expand |
| decrease | drop, fall, decline, go down, shrink |
| expensive | costly, pricey, not cheap, costs a lot |
| cheap | affordable, inexpensive, good value, won't cost much |
| important | crucial, essential, key, vital, matters a lot |
| difficult | challenging, tough, hard, not easy, tricky |
| popular | well-liked, in demand, trendy, everyone wants |
| effective | works well, successful, does the job, gets results |
| immediately | straight away, right now, at once, without delay |
| approximately | about, around, roughly, more or less |
| frequently | often, a lot, regularly, time and again |
| rarely | hardly ever, not often, seldom, once in a blue moon |

### Section 1 specific

| Question wording | Audio wording |
|-----------------|---------------|
| accommodation | place to stay, room, somewhere to sleep |
| departure date | when you're leaving, check-out |
| arrival date | when you get there, check-in |
| dietary requirements | food allergies, anything you can't eat |
| contact number | phone number, how to reach you, mobile |
| total cost | how much altogether, the whole thing comes to |
| special request | anything extra, particular needs |
| reference number | booking code, confirmation number |

### Section 3 specific (academic)

| Question wording | Audio wording |
|-----------------|---------------|
| methodology | how they did it, approach, the way they... |
| findings | what they found, results showed, it turned out |
| limitation | problem with, weakness, what it couldn't show |
| sample | the people they asked, participants, subjects |
| hypothesis | what they predicted, their theory, they thought |
| significant | big enough to matter, statistically meaningful |
| bias | unfair influence, skewed, one-sided |
| correlation | link between, connection, related to |

---

## Trap density guide

| Level | Self-correction | Attractive-wrong | Paraphrase | Number/Spell | Opinion shift |
|-------|:-:|:-:|:-:|:-:|:-:|
| Foundation | 1 | 2 | 2 (simple) | 2 | 0 |
| Intermediate | 2 | 3 | 3 (medium) | 3 | 1 |
| Advanced | 2 | 4 | 4 (complex) | 3 | 2 |
| Expert | 3 | 5 | 5 (abstract) | 4 | 3 |

---

## Quality checklist for generated distractors

Before finalising any section, verify:

- [ ] Every question has at least ONE identifiable trap mechanism
- [ ] No question has the answer stated verbatim in the audio
- [ ] Self-corrections have a clear signal word/phrase
- [ ] Paraphrases are noted in the annotated transcript
- [ ] Attractive-wrong answers are genuinely plausible (not obviously wrong)
- [ ] Number/spelling traps include the correct spelling/pronunciation
- [ ] Opinion shifts have a clear FINAL position
- [ ] Speaker attribution questions clearly identify who holds each view
- [ ] No two consecutive questions use the SAME trap type
- [ ] Total trap count matches the target for the difficulty level
