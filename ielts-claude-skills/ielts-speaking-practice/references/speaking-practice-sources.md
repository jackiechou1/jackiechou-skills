# Speaking Practice Sources v1.0

## Source style specifications

### TED Talk style

**Characteristics**:
- Opening hook (story, question, or surprising fact)
- Conversational academic tone
- Short paragraphs, punchy sentences mixed with complex ones
- Personal anecdotes + data/research references
- Rhetorical questions to engage audience
- Clear "big idea" repeated throughout
- Strong memorable closing

**Vocabulary profile**: Mid-frequency academic + everyday conversational
**Sentence length**: 10-25 words average, mix of short (impact) and long (explanation)
**Word count**: 600-900 words (equivalent to 5-7 min talk)
**Typical topics**: psychology, technology, education, social issues, science, creativity

**Style markers**:
- "Now, here's what's interesting..."
- "Let me tell you a story..."
- "What if I told you that..."
- "The data shows something remarkable..."
- Direct audience address ("you", "we")

---

### Famous speech style

**Characteristics**:
- Powerful rhetorical devices (anaphora, tricolon, antithesis)
- Emotional appeal + logical argument
- Building rhythm and intensity
- Memorable phrases / sound bites
- Call to action
- Varied pace: slow for emphasis, fast for urgency

**Vocabulary profile**: Elevated but accessible, emotionally charged
**Sentence length**: Highly varied (3-word punches to 40-word flowing passages)
**Word count**: 400-800 words (excerpt or condensed version)
**Typical speakers/events**: graduation speeches, political addresses, humanitarian appeals

**Style markers**:
- Repetition: "I have a dream...", "We shall..."
- Tricolon: "government of the people, by the people, for the people"
- Antithesis: "Ask not what your country can do for you..."
- Short declarative sentences for impact

---

### New Concept English 4 style

**Characteristics**:
- Elegant, precise British English prose
- Clear topic sentences with developed paragraphs
- Balanced argumentation with concession
- Complex sentence structures (relative clauses, participles, inversions)
- Literary/philosophical tone
- Formal register throughout

**Vocabulary profile**: Formal literary + academic, precise word choice
**Sentence length**: 15-35 words average, many complex sentences
**Word count**: 300-500 words (lesson length)
**Typical topics**: science, philosophy, society, nature, history, human behaviour

**Style markers**:
- Inversions: "Not only... but also...", "Seldom do we..."
- Participial phrases: "Having considered all the evidence, we may conclude..."
- Formal hedging: "It would appear that...", "One might argue..."
- Precise connectors: "nevertheless", "notwithstanding", "insofar as"

---

### Financial Times (FT) style

**Characteristics**:
- Authoritative analytical tone
- Data-driven with specific numbers and sources
- Cautious/hedged language for uncertainty
- Clear paragraph structure: claim → evidence → implication
- Professional financial/business vocabulary
- Neutral but informed perspective

**Vocabulary profile**: Business/finance/economics specialised + formal general
**Sentence length**: 20-35 words average, information-dense
**Word count**: 500-800 words
**Typical topics**: markets, policy, trade, corporate strategy, regulation, economics

**Style markers**:
- Attribution: "according to...", "analysts at X suggest..."
- Hedging: "is expected to", "could potentially", "remains to be seen"
- Data integration: "rose 3.2 per cent", "a $4.5bn deal"
- Contrast: "while... however...", "despite... nevertheless..."

---

### The Economist style

**Characteristics**:
- Witty, opinionated, compact prose
- Wordplay, puns, cultural allusions in headlines and openings
- Confident, slightly provocative tone
- Dense information with elegant compression
- British spelling and idiom
- Often begins with a specific scene/anecdote before broadening

**Vocabulary profile**: Sophisticated general + domain-specific, witty/ironic register
**Sentence length**: 15-30 words, but information density is very high
**Word count**: 500-800 words
**Typical topics**: politics, economics, science, culture, international affairs

**Style markers**:
- Compressed style: noun phrases ("a post-pandemic economic recovery")
- Parenthetical asides: "The plan—if it can be called that—was doomed"
- Em dashes for insertion
- Understated humour and irony
- References: "As Keynes once observed..."

---

## Web crawling specifications

### Supported crawl targets

| Source | URL pattern | Method | Notes |
|--------|-----------|--------|-------|
| TED | `ted.com/talks/*/transcript` | Requests + BeautifulSoup | Transcripts are public |
| FT | `ft.com/content/*` | Requests + BS4 | Free articles only (may hit paywall) |
| Economist | `economist.com/*/` | Requests + BS4 | Some free, most paywalled |
| Generic | Any URL | Requests + BS4 / readability | Fallback generic parser |

### Crawl rules

1. **Respect robots.txt**: Check before crawling.
2. **Rate limiting**: Max 1 request per 5 seconds.
3. **User-Agent**: Use a browser-like UA string.
4. **Paywall handling**: If 403/paywall detected, log warning and fall back to generation.
5. **Content extraction**: Use `readability-lxml` or `newspaper3k` for clean text extraction.
6. **Attribution**: Always include original URL, author, date in metadata.
7. **No redistribution**: Crawled content is for personal study only. Note in output.

### Fallback strategy

```
1. Try crawl with provided URL
2. If success → use real content → mark "Source: {publication}, {date}"
3. If fail (paywall/404/timeout) → generate original → mark "Source: Original (inspired by {style})"
4. Always inform user which path was taken
```

---

## Difficulty auto-matching logic

```python
def auto_level(source: str, topic: str = "", lesson: int = 0) -> str:
    """Auto-assign difficulty level based on source type."""
    if source == "nce4":
        return "foundation" if lesson <= 24 else "intermediate"
    elif source == "ted":
        # Simple topics = intermediate, complex = advanced
        complex_topics = ["neuroscience", "economics", "philosophy", "quantum"]
        return "advanced" if any(t in topic.lower() for t in complex_topics) else "intermediate"
    elif source == "speech":
        return "intermediate"  # most speeches are accessible
    elif source == "ft":
        return "advanced"
    elif source == "economist":
        return "expert" if "leaders" in topic.lower() else "advanced"
    else:
        return "intermediate"  # default
```

---

## Source selection guidelines

1. **For Foundation learners**: NCE4 early lessons, simple TED talks (everyday topics).
2. **For Intermediate learners**: TED (science/education), famous speeches, NCE4 later lessons.
3. **For Advanced learners**: FT features, Economist briefings, complex TED talks.
4. **For Expert learners**: Economist leaders/special reports, academic keynotes.
5. Rotate sources across sessions to expose learners to varied registers.
6. Match source to learner's interest when possible (ask if not specified).
