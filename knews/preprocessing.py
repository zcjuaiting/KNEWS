import re

_STOPWORDS = frozenset(
    """
    a about above after again against all am an and any are aren't as at be
    because been before being below between both but by can cannot could
    couldn't did didn't do does doesn't doing don't down during each few
    for from further had hadn't has hasn't have haven't having he he'd he'll
    he's her here here's hers herself him himself his how how's i i'd i'll
    i'm i've if in into is isn't it it's its itself let's me more most mustn't
    my myself no nor not of off on once only or other ought our ours ourselves
    out over own same shan't she she'd she'll she's should shouldn't so some
    such than that that's the their theirs them themselves then there there's
    these they they'd they'll they're they've this those through to too under
    until up very was wasn't we we'd we'll we're we've were weren't what
    what's when when's where where's which while who who's whom why why's
    with won't would wouldn't you you'd you'll you're you've your yours
    yourself yourselves

    said says say according also would could may might must new year years
    one two three four five six seven eight nine ten first second third
    percent per cent people million billion government philippines philippine
    manila today yesterday tomorrow day week month time make made get got
    take taken like just will within without since across among around
    because become becomes became come came going went much many few little
    big large small next last every other another some any each own same
    both either neither nor but yet however although though while whereas
    unless except even only just rather quite really very
    """.split()
)

_HTML_TAG_RE = re.compile(r"<[^>]+>")
_HTML_ENTITY_RE = re.compile(r"&[a-zA-Z0-9#]+;")
_PUNCT_RE = re.compile(r"[^\w\s]", flags=re.UNICODE)
_NON_ASCII_RE = re.compile(r"[^\x00-\x7F]+")
_WS_RE = re.compile(r"\s+")


def remove_html(text):
    if not text:
        return ""
    text = _HTML_TAG_RE.sub(" ", text)
    text = _HTML_ENTITY_RE.sub(" ", text)
    return text


def normalize_whitespace(text):
    if not text:
        return ""
    return _WS_RE.sub(" ", text).strip()


def remove_punctuation(text):
    if not text:
        return ""
    text = _PUNCT_RE.sub(" ", text)
    return text


def remove_stopwords(tokens):
    return [t for t in tokens if t not in _STOPWORDS and len(t) >= 2]


def tokenize(text):
    if not text:
        return []
    return [t.lower() for t in text.split()]


def preprocess(text):
    if not text:
        return []

    text = remove_html(text)
    text = _NON_ASCII_RE.sub(" ", text)
    text = text.lower()
    text = remove_punctuation(text)
    text = normalize_whitespace(text)
    tokens = tokenize(text)
    tokens = remove_stopwords(tokens)

    return tokens


def preprocess_to_string(text):
    return " ".join(preprocess(text))