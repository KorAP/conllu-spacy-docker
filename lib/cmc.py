"""
Deterministic corrections for German CMC tokens (tweets, YouTube comments, talk pages).

de_core_news_* was trained on newspaper text and has no analysis for emoji, emoticons,
URLs or "gibts", so it guesses nouns, pronouns or subjunctive verbs. Only closed classes
that are recognisable from the form alone are corrected; everything that needs context
stays the model's decision, and the text the model sees is not changed.
"""
import re

# Emoji and dingbats, optionally joined or modified (skin tone, ZWJ, variation selector, flags, keycaps)
_EMOJI = re.compile(
    r"(?:[0-9#*]\uFE0F?\u20E3|\[_EMOJI:[^\]]+\]|"
    r"(?:[\U0001F000-\U0001FAFF\u2600-\u27BF\u231A\u231B\u23E9-\u23FA\u2B05-\u2B07\u2B1B\u2B1C\u2B50\u2B55]"
    r"[\uFE0E\uFE0F\u200D\u2640\u2642\U000E0020-\U000E007F]*)+)")
# The tokenizer keeps some emoticons with an inner space ("; )") as one token.
# ":3" is left out on purpose: in talk pages it is mostly the rest of a time ("23 :39").
# Neither are "0.0", "u.U", "*.*", "^3" and "://", which are common in Usenet and talk pages.
_EMOTICON = re.compile(
    r"[:;] ?['`´]?[-^oO~]? ?(?:([)(\]\[}{|*@$])\1*|[/\\]|[DPpOo]+)|=-?(?:\)+|\(+|[DP]+|/)|\(+[-^o]?[:;]|"
    r"[xX]D+|<3+|\^\^+|([\^*\-~oO0TuU])_+\2|([\^\-])\.+\3|>[._]+<|o[._]+O|O[._]+o|:[a-z]+(?:_[a-z]+)*:")
_URL = re.compile(r"(?:https?|ftp)://\S+|www\.\S+\.\S+|[\w.+-]+@[\w-]+(?:\.[\w-]+)+", re.I)
_ADDRESS = re.compile(r"@\w+")
_HASHTAG = re.compile(r"#\w*[^\W\d_]\w*")
# Same vowel throughout, so that "hohe" stays an adjective
_LAUGHTER = re.compile(r"(?:[bm]?[wu]?a)?(h[aeio])\1+h*", re.I)
_SENTENCE_PUNCT = re.compile(r"[?!.…]{2,}")

_PRES3, _PAST3, _SUBJ3 = (f"Mood={m}|Number=Sing|Person=3|Tense={t}|VerbForm=Fin"
                          for m, t in (("Ind", "Pres"), ("Ind", "Past"), ("Sub", "Past")))
_PRES1, _PRES2, _SUBJ2 = (f"Mood={m}|Number=Sing|Person={p}|Tense={t}|VerbForm=Fin"
                          for m, p, t in (("Ind", 1, "Pres"), ("Ind", 2, "Pres"), ("Sub", 2, "Past")))

# Finite verb + cliticised "es" (gibts, gibt's) or "du" (haste): form -> (lemma, XPOS, FEATS)
_CLITIC_ES = {
    "gibt": ("geben", "VVFIN", _PRES3), "gab": ("geben", "VVFIN", _PAST3), "gäb": ("geben", "VVFIN", _SUBJ3),
    "geht": ("gehen", "VVFIN", _PRES3), "ging": ("gehen", "VVFIN", _PAST3), "steht": ("stehen", "VVFIN", _PRES3),
    "kommt": ("kommen", "VVFIN", _PRES3), "läuft": ("laufen", "VVFIN", _PRES3), "liegt": ("liegen", "VVFIN", _PRES3),
    "macht": ("machen", "VVFIN", _PRES3), "sieht": ("sehen", "VVFIN", _PRES3), "klappt": ("klappen", "VVFIN", _PRES3),
    "stimmt": ("stimmen", "VVFIN", _PRES3), "reicht": ("reichen", "VVFIN", _PRES3), "heißt": ("heißen", "VVFIN", _PRES3),
    "heisst": ("heißen", "VVFIN", _PRES3),
    "find": ("finden", "VVFIN", _PRES1), "glaub": ("glauben", "VVFIN", _PRES1), "hab": ("haben", "VAFIN", _PRES1),
    "ist": ("sein", "VAFIN", _PRES3), "war": ("sein", "VAFIN", _PAST3), "wär": ("sein", "VAFIN", _SUBJ3),
    "hat": ("haben", "VAFIN", _PRES3), "hätt": ("haben", "VAFIN", _SUBJ3), "wird": ("werden", "VAFIN", _PRES3),
    "kann": ("können", "VMFIN", _PRES3), "muss": ("müssen", "VMFIN", _PRES3), "soll": ("sollen", "VMFIN", _PRES3),
}
_CLITIC_DU = {
    # Could be "hasten", but never was in 13 million tokens of press, wiki talk, tweets, comments and Usenet
    "haste": ("haben", "VAFIN", _PRES2), "biste": ("sein", "VAFIN", _PRES2), "wirste": ("werden", "VAFIN", _PRES2),
    "hättste": ("haben", "VAFIN", _SUBJ2), "wärste": ("sein", "VAFIN", _SUBJ2),
    "kannste": ("können", "VMFIN", _PRES2), "willste": ("wollen", "VMFIN", _PRES2),
    "sollste": ("sollen", "VMFIN", _PRES2), "darfste": ("dürfen", "VMFIN", _PRES2),
    "gehste": ("gehen", "VVFIN", _PRES2), "kommste": ("kommen", "VVFIN", _PRES2), "machste": ("machen", "VVFIN", _PRES2),
    "siehste": ("sehen", "VVFIN", _PRES2), "weißte": ("wissen", "VVFIN", _PRES2), "weisste": ("wissen", "VVFIN", _PRES2),
    "meinste": ("meinen", "VVFIN", _PRES2), "findste": ("finden", "VVFIN", _PRES2), "glaubste": ("glauben", "VVFIN", _PRES2),
    "kriegste": ("kriegen", "VVFIN", _PRES2), "brauchste": ("brauchen", "VVFIN", _PRES2),
}


# Same form for "ich" and "er/sie/es": keep the person if the model says first
_SYNCRETIC = ("gab", "gäb", "ging", "war", "wär", "hätt", "kann", "muss", "soll")


def _clitic(form, xpos, feats):
    # Names and foreign words are left alone ("Star Wars")
    if xpos in ("NE", "FM") or xpos == "NN" and form in ("Wars", "Hats", "Finds"):
        return None
    low = re.sub("[’´`]", "'", form.lower())
    if low.endswith("s"):
        verb = low[:-1].rstrip("'")
        if verb in _CLITIC_ES:
            lemma, tag, new_feats = _CLITIC_ES[verb]
            if verb in _SYNCRETIC and "Person=1" in feats:
                new_feats = new_feats.replace("Person=3", "Person=1")
            return lemma, tag, new_feats
    return _CLITIC_DU.get(low)


def correct(form, lemma, upos, xpos, feats):
    """Return the (lemma, UPOS, XPOS, FEATS) to write for a token, corrected if it is an unambiguous CMC form."""
    if _EMOJI.fullmatch(form) or _EMOTICON.fullmatch(form):
        return form, "SYM", "XY", "_"
    if _URL.fullmatch(form) or _ADDRESS.fullmatch(form):
        return form, "PROPN", "NE", "_"
    if _HASHTAG.fullmatch(form):
        return form, upos, xpos, feats
    if _LAUGHTER.fullmatch(form):
        return form.lower(), "INTJ", "ITJ", "_"
    if _SENTENCE_PUNCT.fullmatch(form) and not xpos.startswith("$"):
        return "--", "PUNCT", "$." if "?" in form or "!" in form else "$(", "_"
    hit = _clitic(form, xpos, feats)
    if hit:
        # "sein", "haben" and modals can be either, full verbs cannot
        return hit[0], "VERB" if hit[1] == "VVFIN" or upos == "VERB" else "AUX", hit[1], hit[2]
    return lemma, upos, xpos, feats
