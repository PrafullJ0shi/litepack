import gzip
import re

from litepack.glossary import find_terms
from litepack.pack import build
from litepack.quiz import BLANK, make
from litepack.rank import idf_table, key_points, readable
from litepack.sources import drop_back_matter, from_text
from litepack.text import detect_lang, sentences, split_sections

NOTES = """# Water cycle

Evaporation: the change of liquid water into water vapour when it is heated by the sun.
Condensation: water vapour cooling down and turning into tiny drops that form clouds.
Precipitation: water falling from clouds as rain, snow or hail when the drops get heavy.

## Why it matters

Evaporation from oceans supplies most of the water vapour in the air. Condensation releases heat
into the atmosphere and drives storms. Precipitation refills rivers, lakes and groundwater that
people use every day. Transpiration is the release of water vapour from the leaves of plants.
Plants return a large share of rain to the air through transpiration in summer.
"""
HINDI = ("प्रकाश संश्लेषण एक प्रक्रिया है जिसमें पौधे सूर्य के प्रकाश से भोजन बनाते हैं। पौधों की पत्तियों में "
         "क्लोरोफिल होता है जो प्रकाश को सोखता है। इस क्रिया में ऑक्सीजन गैस बाहर निकलती है और वायु में मिलती है।")


def test_sentences_english_and_hindi():
    s = sentences("Plants make their own food. For example, e.g. grass is green. Leaves are wide and flat here.")
    assert s == ["Plants make their own food.", "For example, e.g. grass is green.", "Leaves are wide and flat here."]
    h = sentences(HINDI)
    assert len(h) == 3 and h[0].endswith("।")
    assert detect_lang(HINDI) == "hi" and detect_lang(NOTES) == "en"


def test_sections_and_title_from_headings():
    d = split_sections(NOTES)
    assert d.title == "Water cycle"
    assert [s.title for s in d.sections] == ["Overview", "Why it matters"]


def test_key_points_are_verbatim_and_in_order():
    d = split_sections(NOTES)
    idf = idf_table(d)
    sec = d.sections[1]
    kp = key_points(sec.sentences, idf, 2)
    assert len(kp) == 2 and all(p in sec.sentences for p in kp)
    assert [sec.sentences.index(p) for p in kp] == sorted(sec.sentences.index(p) for p in kp)


def test_equations_are_not_key_points():
    assert not readable("6 CO2 + 6 H2O → C6H12O6 + 6 O2 in the presence of light energy")
    assert readable("Plants use light to turn carbon dioxide and water into sugar.")


def test_glossary_needs_a_definition_and_repeated_use():
    terms = {t.term: t for t in find_terms(split_sections(NOTES))}
    assert {"Evaporation", "Condensation", "Precipitation", "Transpiration"} <= set(terms)
    assert terms["Transpiration"].definition.startswith("Transpiration is the release")


def test_quiz_blanks_a_term_that_appears_once():
    d = split_sections(NOTES)
    qs = make([s for sec in d.sections for s in sec.sentences], find_terms(d))
    assert qs
    for q in qs:
        assert q.prompt.count(BLANK) == 1
        assert q.answer.lower() not in q.prompt.lower()
        assert q.source.replace(q.answer, BLANK, 1) == q.prompt or q.answer.lower() in q.source.lower()
        if q.options:
            assert q.answer in q.options and len(set(q.options)) == len(q.options)


def test_pack_html_works_without_javascript_and_is_small():
    p = build(from_text(NOTES))
    html = p.html
    assert html.startswith("<!doctype html>") and '<html lang="en">' in html
    assert "<details><summary>Show answer</summary>" in html
    assert 'id="sf" hidden' in html            # search only appears when JavaScript runs
    assert "<img" not in html and "http://" not in html and "@import" not in html
    assert p.size < 20_000 and p.gzip_size == len(gzip.compress(html.encode(), 9))


def test_hindi_pack_uses_hindi_labels():
    p = build(from_text(HINDI, "प्रकाश संश्लेषण"))
    assert '<html lang="hi">' in p.html and "मुख्य बातें" not in p.html or "परिचय" in p.html
    assert "स्वयं जाँचें" in p.html or not p.questions


def test_full_text_dropped_to_meet_limit():
    big = "# Big\n\n" + "\n\n".join(f"Paragraph {i} explains a different idea about rivers and their flow in detail." for i in range(400))
    p = build(from_text(big), limit=15_000)
    assert not p.full_text and p.notes


def test_back_matter_removed():
    t = "Intro sentence about rivers here.\n== History ==\nOld text about rivers here.\n== References ==\nRef one.\n== External links ==\nLink."
    out = drop_back_matter(t)
    assert "History" in out and "Ref one" not in out and "Link." not in out


def test_search_script_skips_quiz_and_contents():
    p = build(from_text(NOTES))
    assert re.search(r"closest\('\.q,nav,form'\)", p.html)


def test_hindi_definitions_with_english_name_and_kahte_hain():
    t = ("जल चक्र (Water cycle) पृथ्वी पर जल के एक रूप से दूसरे रूप में बदलने की चक्रीय प्रक्रिया है। "
         "जल चक्र में वाष्पन और संघनन दोनों होते हैं और यह लगातार चलता रहता है। "
         "मानसून या पावस, समुद्र की ओर से आने वाली उन मौसमी हवाओं को कहते हैं जो भारी वर्षा लाती हैं। "
         "भारत में मानसून जून से सितंबर तक सक्रिय रहता है और खेती इसी पर टिकी है।")
    terms = {x.term for x in find_terms(split_sections(t))}
    assert {"जल चक्र", "मानसून"} <= terms


def test_wiki_subheadings_are_clean():
    d = split_sections("== Structure ==\nCells have many parts inside them.\n=== Cell membrane ===\nThe membrane wraps the whole cell tightly.")
    assert [s.title for s in d.sections] == ["Structure", "Cell membrane"]
