"""An English lexicon for rejecting ordinary words as identifiers.

The dominant false-positive class in claim extraction is English grammar read
as a technical assertion: "requires authentication", "make arrangements",
"needs attention". Requiring backtick markup suppresses these but also
discards most true claims, because real documentation marks up inconsistently.

A lexicon check separates the two cases without that cost. A candidate is
rejected when it is an ordinary English word AND carries no package-shaped
evidence (a version, a code span, an install command, or orthography that
English words do not have, such as an internal digit, hyphen or underscore).

The list is deliberately weighted toward the vocabulary that actually appears
next to dependency and command verbs in software documentation, rather than
being a general-purpose dictionary.
"""

from __future__ import annotations

import re

COMMON_ENGLISH: frozenset[str] = frozenset("""
a about above access according account across action active add added addition
additional advance advanced after again against all allow allowed allows almost
along already also although always among amount an analysis and another answer
any anyone anything apart appear appears application applications apply approach
appropriate are area argument arguments around arrangement arrangements as ask
aspect assume assumed at attention author authentication authorization
authorisation available avoid away back backward bad base based basic be became
because become becomes been before begin beginning behavior behaviour behind
being below best better between beyond big block body both bottom box break
bring build building built business but by call called calling calls can cannot
capability care careful case cases catch caution certain chance change changed
changes changing channel check checked choice choose chosen clean clear clearly
click client close closed code collection column combination come comes command
comment common communication community company compare comparison compatible
complete completed completely complex component components compression compute
computer concept concern condition configuration confirm connection consider
consistent constant contact contain contains content context continue control
convention conversion copy core correct correctly cost could count course cover
create created creating creation current currently custom customer cut data
date day deal decide decision default define defined definition delete delivery
depend dependency describe described description design desired detail details
detect determine develop development device did difference different difficult
direct direction directly disable disabled discussion display do document
documentation does done down download draw drive drop due during each early
easier easily easy edit effect effective effort either element else email empty
enable enabled encoding end enough ensure enter entire entry environment equal
error errors especially essential etc even event eventually ever every example
examples except exception execute exist existing exit expect expected
experience explain explicit export express extension external extra fact fail
failure fall false family far fast feature features feedback few field file
files fill filter final finally find first fit fix fixed flag flow focus follow
following for force form format forward found four frame free from front full
function functions further future general generally generate get give given
global go goal good got graph great greater group grow guarantee guide handle
handling happen hard has have having head header help here high higher history
hold home hook host how however http human idea identify if image implement
implementation import important improve in include included includes including
increase indeed independent index individual info information initial input
insert inside instance instead instruction integration interface internal
internet into introduce is issue issues it item items its itself job join just
keep key kind know known label language large last later latest launch layer
lead learn least leave left length less let letter level library license life
light like likely limit limited line link list little live load local location
lock log logic login long longer look loop loss lot low lower machine made main
maintain major make making manage management manager mandatory manual many map
mark market master match material matter may maybe mean meaning means media
medium meet member memory mention menu message method middle might mind minimum
minor mode model modern modify module moment money monitor month more most move
much multiple must name named native natural near necessary need needed needs
network never new next nice no node none nor normal normally not note nothing
notice now number object obtain obvious of off offer office official often ok
old on once one only open operation operator opinion option optional options or
order organization original other others otherwise our out outer output outside
over overall overview own package page pair parameter parent part particular
partner pass password past patch patches path pattern people per perfect perform performance
moderate aggressive alive keep well done via plus minus etc ok yes no maybe
perhaps period permission person phase phone physical pick picture piece place
plan platform play please plugin point policy pool poor popular port portion
position positive possible post potential power practice prefer prepare present
press pretty prevent previous price primary print prior priority private
probably problem procedure process produce product program project proper
properly property protect protocol provide provided provides public pull
purpose push put quality query question quick quickly quite raise random range
rate rather reach read reading ready real really reason receive recent
recommend record reduce refer reference regard region register regular related
relation release relevant remain remember remote remove render repeat replace
report request require required requirement requires research reset resource
respect response responsible rest restart result return review right risk role
room root round route row rule run running safe same save say scale scenario
schedule scheme scope screen script search second section secure security see
seem select send sense sensitive separate sequence series serious serve server
service session set setting settings setup several shall shape share short
should show shown side sign signal significant similar simple simply since
single site situation size skip small so social soft software solution solve
some someone something sometimes soon sort sound source space special specific
specify speed spend split staff stage stand standard start state statement
station status stay step still stop storage store story straight strategy
stream strict string strong structure study style subject submit success such
suggest suitable summary supply support supported suppose sure surface switch
system table take target task team technical technique technology tell template
term test text than that the their them then theory there therefore these they
thing think third this those though thought thread three through throw thus
time title to today together token too tool top topic total touch toward track
connect worker workers ctx them us him her its ours theirs proxy master slave
handler handlers listener listeners parser parsers writer readers reader
trade traffic transfer transform tree trigger true trust try turn two type
typical typically under understand union unique unit unless until up update
upgrade upload upon usage use used useful user users using usually valid value
variable various version very via view visible visit volume wait want warning
watch way we web week weight welcome well what when where whether which while
who whole why wide will window wish with within without word work working world
would write writing wrong year yes yet you young your zone
""".split())

# Orthography that ordinary English words do not have.
_PACKAGE_SHAPE = re.compile(r"[\d_]|^py|py$|\d$", re.IGNORECASE)

# "Server-Name-Indication" is a capitalised English phrase, not a package.
_TITLE_PHRASE = re.compile(r"^[A-Z][a-z]+(?:-[A-Z][a-z]+)+$")

# Members of the standard library that appear in prose as bare calls.
_STDLIB_MEMBERS: set[str] = set()
for _mod in ("os", "sys", "io", "re", "json", "time", "shutil", "socket",
             "subprocess", "pathlib", "logging", "itertools", "functools",
             "collections", "typing", "datetime", "math", "signal", "errno"):
    try:
        _STDLIB_MEMBERS |= {
            n for n in dir(__import__(_mod)) if not n.startswith("_")
        }
    except ImportError:  # pragma: no cover
        pass

# Placeholder identifiers used to illustrate a naming convention. They are not
# claims about this repository and must never be verified against it.
PLACEHOLDERS = frozenset({
    "foo", "bar", "baz", "qux", "quux", "spam", "eggs", "ham", "example",
    "myapp", "mypackage", "mymodule", "yourapp", "somename", "something",
    "xxx", "todo", "placeholder", "mycommand", "mygroup", "myproject",
})


def is_placeholder(token: str) -> bool:
    parts = re.split(r"[_\-./]", token.lower())
    return any(p in PLACEHOLDERS for p in parts if p)


def is_stdlib_member(token: str) -> bool:
    return token in _STDLIB_MEMBERS


def _stems(token: str) -> set[str]:
    """Crude morphological variants, enough to catch plurals and gerunds."""
    t = token.lower()
    out = {t}
    for suffix, repl in (
        ("ies", "y"), ("es", ""), ("s", ""), ("ing", ""), ("ing", "e"),
        ("ed", ""), ("ed", "e"), ("ly", ""), ("ment", ""), ("tion", "te"),
    ):
        if t.endswith(suffix) and len(t) - len(suffix) >= 3:
            out.add(t[: -len(suffix)] + repl)
    return out


def is_english_word(token: str) -> bool:
    """True when the token, or a simple stem of it, is ordinary English."""
    token = token.strip(".,;:!?\"'")
    if not token:
        return True
    if _TITLE_PHRASE.match(token):
        return True
    # A hyphenated phrase whose every segment is English is still English:
    # "keep-alive", "well-known", "up-to-date".
    if "-" in token:
        segs = [s for s in token.split("-") if s]
        if len(segs) > 1 and all(_stems(s) & COMMON_ENGLISH for s in segs):
            return True
    return bool(_stems(token) & COMMON_ENGLISH)


def looks_like_package(token: str) -> bool:
    """True when orthography alone marks the token as an identifier."""
    if not token:
        return False
    if _TITLE_PHRASE.match(token):
        return False
    if _PACKAGE_SHAPE.search(token):
        return True
    # CamelCase or a dotted path is never an ordinary word
    if any(c.isupper() for c in token[1:]) or "." in token:
        return True
    return False


def plausible_identifier(token: str) -> bool:
    """A candidate survives when it is not plain English, or is shaped like code."""
    return looks_like_package(token) or not is_english_word(token)
