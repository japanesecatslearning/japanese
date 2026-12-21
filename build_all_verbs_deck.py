from __future__ import annotations

import html
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
CARD_PATTERN = re.compile(r'^\s*\{\s*id:\s*\d+\b[^\r\n]*$', re.MULTILINE)


def property_value(line: str, name: str) -> str:
    match = re.search(rf'\b{name}:\s*"((?:\\.|[^"\\])*)"', line)
    if not match:
        return ""
    return html.unescape(match.group(1).replace('\\"', '"').replace('\\\\', '\\'))


def is_verb(kanji: str, reading: str, estonian: str) -> bool:
    japanese = reading or kanji
    est = estonian.lower()

    verbal_estonian = bool(re.search(
        r"\b(?:olema|olev|olevat|tegema|teha|minema|minna|tulema|tull?a|"
        r"käima|lähema|lähe[bm]|tule[bm]|saama|saab|saada|võima|võib|või[ad]|"
        r"peama|peab|tohib|pidama|jääma|vajama|tundma|teadma|nägema|kuulma|"
        r"rääkima|ütlema|lugema|kirjutama|õppima|õppida|küsima|mõtlema|"
        r"otsima|leidma|leida|vajama|ostma|müüma|maksma|tegema|sööma|jooma|"
        r"magama|töötama|seisma|istuma|põgenema|surema|sündima|abielluma|"
        r"tajuma|meeldima|armastama|vihkama|kartma|looma|muutma|vahetama|"
        r"näitama|seletama|kontrollima|kasutama|hakkama|lõppema|alustama|"
        r"lõpetama|jutustama|koristama|pesema|kuivama|süüa|joosta|tunda|näha|"
        r"kuulda|teada|tooma|viima|võtta|panema|panema|panna|siirduma)\b",
        est,
    ))
    if verbal_estonian:
        return True

    if re.search(r"\b[\wäöõü]+(?:ma|da|ta)\b", est) and not re.fullmatch(r"(?:ema|maa|tema|sõnada)", est):
        return True

    construction = (
        "する" in japanese or "なる" in japanese or "くる" in japanese
        or "いる" in japanese or "ある" in japanese
        or re.search(r"(?:する|なる|くる|いる|ある)$", japanese) is not None
    )
    if construction:
        return True

    return False


def illustration_for(kanji: str, reading: str, estonian: str) -> dict[str, str]:
    text = f"{kanji} {reading} {estonian}".lower()

    rules = [
        (r"travel|reis|välisriik|maailma|reisim", "✈️", "🗺️", "traveling or visiting a place"),
        (r"eat|söö|eating|toit", "🍽️", "😋", "eating or enjoying a meal"),
        (r"drink|joo|jooma", "🥛", "😋", "drinking"),
        (r"sleep|maga|uni", "😴", "🛏️", "sleeping or going to bed"),
        (r"walk|run|jaluta|jookse|jooks|kõnd", "🚶", "➡️", "moving by walking or running"),
        (r"see|nägema|vaata|vaatama|nägu", "👀", "🔍", "looking at or seeing something"),
        (r"hear|kuul|kuulma", "👂", "🔊", "hearing a sound"),
        (r"speak|rääki|ütle|kõnele|hääle", "🗣️", "💬", "speaking or saying something"),
        (r"read|lugema|lugeda|read", "📖", "👀", "reading text"),
        (r"write|kirjut|kirjuta", "✍️", "📝", "writing something down"),
        (r"study|learn|õppi|õpima|õppida", "📚", "✏️", "studying or learning"),
        (r"teach|õpet", "🏫", "🧑", "teaching or guiding a student"),
        (r"work|töö|tööt", "🛠️", "💼", "working at a task"),
        (r"buy|ost|purchase", "🛒", "💳", "buying an item"),
        (r"sell|müü", "🏷️", "💶", "selling an item"),
        (r"pay|maksa|maksma|maksu", "💳", "💶", "making a payment"),
        (r"open|ava|avam|augu", "🔓", "🚪", "opening something"),
        (r"close|sulge|sulgema", "🔒", "🚪", "closing something"),
        (r"enter|sisse|tulla sisse", "🚪", "➡️", "entering a place"),
        (r"exit|välju|lahku|lahkuma", "🚪", "⬅️", "leaving a place"),
        (r"wait|oota|ootama", "⏳", "🪑", "waiting for something"),
        (r"meet|kohtuma|koht|tutv", "🤝", "🙂", "meeting someone"),
        (r"live|elama|elada", "🏠", "🌿", "living in a place or state"),
        (r"come|tule|saabub", "🚶", "🏠", "coming toward a place"),
        (r"go|mine|minema|lähe", "🚶", "➡️", "going from one place to another"),
        (r"think|mõtle|arvam", "🤔", "💭", "thinking carefully"),
        (r"know|tea|teadma", "💡", "🧠", "knowing or realizing something"),
        (r"remember|mälet|meenu", "🧠", "📸", "remembering a memory"),
        (r"forget|unusta", "🧠", "❓", "forgetting something"),
        (r"like|meeldi", "😊", "💗", "liking or preferring something"),
        (r"love|armas|armast", "❤️", "🤗", "loving or caring for someone"),
        (r"angry|vihas|vihast", "😠", "💢", "feeling anger"),
        (r"sad|kurb|pettunud", "😢", "☔", "feeling sad or disappointed"),
        (r"happy|rõõm|õnnel|rahul", "😊", "🌟", "feeling happy"),
        (r"cry|nutma|nut", "😢", "💧", "crying"),
        (r"laugh|naera|naer", "😂", "🎉", "laughing"),
        (r"help|aita|abist|hoolits", "🤝", "💗", "helping or caring for someone"),
        (r"die|sure|surema|surm", "🕯️", "🪽", "dying or coming to an end"),
        (r"fall|kuk|kukuma", "⬇️", "🍂", "falling or dropping"),
        (r"win|võit|võidu", "🏆", "🥇", "winning a contest"),
        (r"lose|kaota|kaota", "📉", "😔", "losing or being defeated"),
        (r"rain|vihma|vihm|sade", "🌧️", "☔", "rainy weather"),
        (r"snow|lume|lum", "❄️", "☃️", "snowy weather"),
        (r"exam|eksam|intervjuu", "📝", "🎓", "taking an exam or interview"),
        (r"phone|telef|kõne", "☎️", "📞", "making a phone call"),
        (r"clean|puhas|puhast|korist", "🧹", "✨", "cleaning or tidying"),
        (r"wash|pesu|pesema", "🧼", "🚿", "washing or bathing"),
        (r"cook|küpset|keet|toiduvalmist", "🍳", "🥘", "cooking food"),
        (r"wear|kanna|riiet|jalanõu", "👕", "👟", "wearing clothing or footwear"),
        (r"transport|auto|buss|rong|lend", "🚗", "🛣️", "moving by transport"),
        (r"change|muut|vaheta", "🔄", "📦", "changing or exchanging something"),
        (r"answer|vastus|vastama", "💬", "✅", "giving an answer"),
        (r"ask|küsi|küsim", "❓", "💬", "asking a question"),
        (r"begin|algama|alusta|hakka", "▶️", "🌱", "beginning an action"),
        (r"finish|lõpeta|lõppe|lõp", "🏁", "✅", "finishing an action"),
    ]

    for pattern, symbol, detail, description in rules:
        if re.search(pattern, text, re.IGNORECASE):
            return {"symbol": symbol, "detail": detail, "description": description}

    if re.search(r"olema|olev|olevat|seisund|olema", text):
        return {"symbol": "🟦", "detail": "•", "description": "a state or condition of being"}
    if re.search(r"lahku|kaduma|kadunud|kadus", text):
        return {"symbol": "👋", "detail": "💨", "description": "someone or something leaving or disappearing"}
    if re.search(r"tegema|tehte|toim|tähend|muut", text):
        return {"symbol": "🎬", "detail": "⚙️", "description": "performing or carrying out an action"}
    return {"symbol": "🎯", "detail": "➡️", "description": "performing or experiencing the stated verb meaning"}


def main() -> None:
    cards: list[dict[str, object]] = []

    for chapter in range(1, 24):
        for deck_type in ("words", "kanji"):
            path = ROOT / f"chapter{chapter}_{deck_type}.html"
            if not path.is_file():
                continue
            source = path.read_text(encoding="utf-8")
            for line in CARD_PATTERN.findall(source):
                kanji = property_value(line, "kanji")
                reading = property_value(line, "reading")
                estonian = property_value(line, "estonian")
                if not (kanji or reading or estonian):
                    continue
                if is_verb(kanji, reading, estonian):
                    particles = property_value(line, "particles")
                    cards.append({
                        "kanji": kanji,
                        "reading": reading,
                        "estonian": estonian,
                        "particles": particles,
                        "sources": f"Chapter {chapter} {deck_type.title()}",
                    })

    deduped: dict[tuple[str, str, str], dict[str, object]] = {}
    for card in cards:
        key = (str(card["kanji"]), str(card["reading"]), str(card["estonian"]))
        existing = deduped.get(key)
        particles = str(card["particles"])
        if existing is None:
            deduped[key] = {**card, "particles": particles}
            continue
        existing_particles = str(existing["particles"])
        hints = [hint.strip() for hint in re.split(r"[;；]", existing_particles) if hint.strip()]
        for hint in re.split(r"[;；]", particles):
            hint = hint.strip()
            if hint and hint not in hints:
                hints.append(hint)
        existing["particles"] = ";".join(hints)

        existing_sources = [source.strip() for source in str(existing["sources"]).split(";") if source.strip()]
        source = str(card["sources"])
        if source not in existing_sources:
            existing_sources.append(source)
        existing["sources"] = ";".join(existing_sources)

    output_cards: list[str] = []
    illustrations: list[str] = []
    for index, card in enumerate(deduped.values(), start=1):
        parts = [f'id: {index}', f'kanji: "{card["kanji"]}"', f'reading: "{card["reading"]}"', f'estonian: "{card["estonian"]}"']
        if card["particles"]:
            particles = str(card["particles"]).replace('"', r'\"')
            parts.append(f'particles: "{particles}"')
        if card["sources"]:
            sources = str(card["sources"]).replace('"', r'\"')
            parts.append(f'sources: "{sources}"')
        parts.append("active: true")
        output_cards.append("        { " + ", ".join(parts) + " }")

        illustration = illustration_for(str(card["kanji"]), str(card["reading"]), str(card["estonian"]))
        illustrations.append(
            '        { '
            f'symbol: "{illustration["symbol"]}", detail: "{illustration["detail"]}", '
            f'description: "{illustration["description"]}"'
            ' }'
        )

    template = '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#fff1f7">
  <title>All Verbs · Estonian to Japanese Flashcards</title>
  <link rel="stylesheet" href="assets/styles.css">
</head>
<body>
  <script>
    window.DECK_CONFIG = {
      chapter: null,
      type: "words",
      heading: "All Verbs",
      storageKey: "est_jp_flashcards_all_verbs_v1",
      orderStorageKey: "est_jp_flashcards_all_verbs_order_v1",
      cards: [
{cards}
      ],
      illustrations: [
{illustrations}
      ]
    };
  </script>
  <script src="assets/deck.js"></script>
</body>
</html>
'''

    deck = template.replace("{cards}", ",\n".join(output_cards)).replace("{illustrations}", ",\n".join(illustrations))
    (ROOT / "all_verbs.html").write_text(deck, encoding="utf-8")
    print(f"Source verb candidates: {len(cards)}")
    print(f"Deduplicated cards: {len(deduped)}")
    print(f"Duplicates removed: {len(cards) - len(deduped)}")


if __name__ == "__main__":
    main()
