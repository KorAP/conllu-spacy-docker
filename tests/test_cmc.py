"""Rules in lib/cmc.py: what must be corrected and, more importantly, what must be left alone."""
from lib.cmc import correct

GUESS = ("Guess", "NOUN", "NN", "Case=Nom")


def new(form, guess=GUESS):
    return correct(form, *guess)


for form in ("😂", "👩‍🏫", "👍🏽", "❤️", "🇩🇪", "😂😂", ":)", ";-)", "; )", ":'(", "xDD", "^^", "*_*", "-.-", "o.O", "T_T", "=)", ":/", ":'-(", "<3", ":wink:"):
    assert new(form) == (form, "SYM", "XY", "_"), form
for form in ("@Mia_1", "https://t.co/IzSi", "www.ids-mannheim.de", "a.b@ids-mannheim.de"):
    assert new(form) == (form, "PROPN", "NE", "_"), form
assert new("#semibk") == ("#semibk",) + GUESS[1:]
assert new("Hahaha") == ("hahaha", "INTJ", "ITJ", "_")
assert new("!!!") == ("--", "PUNCT", "$.", "_")
assert new("...", ("--", "PUNCT", "$(", "_")) == ("--", "PUNCT", "$(", "_")

wrong = ("gibtsen", "VERB", "VVFIN", "Mood=Sub|Number=Sing|Person=3|Tense=Past|VerbForm=Fin")
for form in ("gibts", "gibt's", "Gibt’s", "gibt´s", "gibt`s"):
    assert new(form, wrong) == ("geben", "VERB", "VVFIN", "Mood=Ind|Number=Sing|Person=3|Tense=Pres|VerbForm=Fin"), form
assert new("wärs", wrong)[0::3] == ("sein", "Mood=Sub|Number=Sing|Person=3|Tense=Past|VerbForm=Fin")
assert new("haste")[:3] == ("haben", "AUX", "VAFIN")
assert new("gibts", ("gibts", "AUX", "VAFIN", "_"))[1:3] == ("VERB", "VVFIN")
assert "Person=1" in new("war's", ("war'sen", "AUX", "VAFIN", "Mood=Ind|Number=Sing|Person=1|Tense=Past|VerbForm=Fin"))[3]

# "hohe" is no laughter, ":3" is usually the rest of a time, "Wars" may be a name
for form in ("0.0", "u.U", "o.T", "*.*", "-.0", "T.0", "^3", "://", "=*/", ");", ":=", "Hats", "hohe", "Hohe", "haha-Effekt", ":3", ":", "(", "!", "#", "@", "3", "a", "Oo", "www", "das", "könnte", "Haus", "x"):
    assert new(form) == GUESS, form
name = ("Wars", "PROPN", "NE", "_")
assert new("Wars", name) == name
print("cmc rules ok")
