from __future__ import annotations

import csv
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
    japanese = (reading or kanji).strip()
    japanese_kanji = kanji.strip()
    est = estonian.lower()

    numeral_text = bool(re.search(
        r"(?:^|[^\w])(?:"
        r"[\d]+(?:[.,]\d+)*(?:\s*(?:korda|protsenti|tuhat|miljon|miljard|sada|euro|jeeni|dollar))?|"
        r"(?:sada|tuhat|miljon|miljard|kolmsada|nelisada|viissada|kuussada|"
        r"seitsesada|kaheksasada|üheksasada)\b|"
        r"(?:esimene|teine|kolmas|neljas|viies|kuu(?:es|te)|seitsmes|kaheksas|üheksas)|"
        r"(?:euro|jeeni|dollar|protsent)[a-z]*\b)",
        est,
        re.IGNORECASE,
    ))
    numeral_japanese = bool(re.search(r"(?:[〇零一二三四五六七八九十百千万億兆]|ユーロ|円|[0-9])", japanese))
    if numeral_text or numeral_japanese:
        return False

    false_positive_japanese = bool(re.search(
        r"^(?:"
        r"どうして|一人で|二人で|三人で|切手|(?:〜|～)まで|後で|右(?:て|手)|左(?:て|手)|"
        r"(?:～|〜)について|みんなで|ところで|歩いて|どうやって|早く|手|そして|りょう手|両手|"
        r"初めて|空手|体いく|(?:〜|～)に代わって(?:〜)?|急いで|乗車|楽しみです|死体|"
        r"失礼します|自分で|全て|(?:〜|～)以内(?:\(ない\))?|屋内(?:\(ない\))?|比べて|よると|"
        r"おかげで|どうしよう|それで|大工|無い|舞台|相手|そんなこと(?:\(は\))?ない|"
        r"家内|国内|思い出|元気でね"
        r")$",
        japanese_kanji,
    ))
    if false_positive_japanese:
        return False

    clearly_actual_verbs = bool(re.search(
        r"(?:手伝う|調べる|引っ越す|〜(?:を借りる|を建てる|が建つ|が足りる|を通る|に通う))",
        japanese_kanji,
    ))
    if clearly_actual_verbs:
        return True

    verbal_construction = bool(re.search(
        r"(?:する|される|できる|なる|くる|いる|ある|いく|ている|てある|てくる|ていく|"
        r"ます|ました|ません|ませんでした|たい|ない|たくない|れる|られる|させる|せる|"
        r"なければ|ばならない|ておく|てみる|てしまう|そうだ|ようだ|ようになる|[てで])$",
        japanese,
    ))
    plain_verb = bool(re.search(r"(?:[うくぐすつぶむる])(?:（[^）]+）)?$", japanese))

    adjective_or_predicate_marker = bool(re.search(r"(?:（な）|[～~]?[い]$|欲しい|嫌い|好き|大嫌い|大好き)", japanese_kanji))
    if adjective_or_predicate_marker and not verbal_construction:
        return False

    false_japanese = (
        r"^(?:"
        r"ピリタ川|元日|今とし|山田さん|東|東口|東日本|おばあさん|車|母|父母|"
        r"会社|毎とし|今年|来年|お正月|年|社長|入学|入社|駅員|サラリーマン|用事|"
        r"初めて|留守(?:\(す\))?番|注意(?:\(する\))?|味そ|広島|〜回|〜君|彼|彼女|"
        r"奥さん|ご主人|奥様|一年中|半年|去年|何度も|どこか|ここ|そこ|あそこ|"
        r"同じ|いつ|いつも|さっき|最近|以前|今|昨日|今日|明日|朝|昼|夜|週末|"
        r"何度も|のんびり|やっぱり|ただ|目上|心|心臓|無理な|無料|無〜|"
        r"感謝(?:\(しゃ\))?|回答|合計|計画|生活|活動|散歩(?:\(する\))?|練習|特集|"
        r"集中(?:\(する\))?|発明|発見|発表|表現(?:\(げん\))?|進歩|経験(?:\(する\))?|体験(?:\(する\))?|"
        r"連続|手続き|題|話題|心配(?:\(ぱい\))?|宿泊(?:\(はく\))?|研究|質(問)?|訪問|"
        r"留守番|駅前|案内|提案|心配|放送|記録|計画|用意|送金|最悪|"
        r"横断(?:\(だん\))?歩道|比較(?:\(かく\))?|対比|化粧(?:\(-しょう\))?|違反|"
        r"検(?:\(けん\))?査|審(?:\(しん\))?査|捜(?:\(そう\))?査|微笑む|"
        r"黒い|大変な|汚い|きょうみがある|"
        r"どうして|一人で|二人で|三人で|切手|〜まで|～まで|後で|右て|左て|あさって|"
        r"～について|みんなで|ところで|このごろ|りょう手|両手|空手|〜に代わって〜|自分で|全て|"
        r"おかげで|それで|工場|大工|最後に|終電|相手|最終回|思い出|家内|おめでとうございます|"
        r"いらっしゃいませ|ようこそ|失礼しました|手|初めて|そして|[〜〜]"
        r")"
    )
    if re.search(false_japanese, japanese_kanji) and not verbal_construction:
        return False

    false_estonian = (
        r"(?:^|[,;\s])(firma|ettevõte|palgatöötaja|firma töötaja|"
        r"vanaema|vanamemm|ema|isa|isa ja ema|mees|naine|laps|töötaja|president|"
        r"nõ|jõgi|Hiroshima|Hiina|Jaapan|kohta|linna|riik|riigi|"
        r"kool|jaam|kohvik|kontor|hotell|maja|tänav|rada|"
        r"aasta|kuu|nädal|tund|päev|homme|täna|eile|eelmine|järgmine|esimene kord|"
        r"mitu korda|praegu|siin|seal|kus|kuidas|miks|millal|palju|"
        r"mina|sina|tema|meie|teie|nemad|kõik|iga|mõni|sama|miski|"
        r"tiitel|pealkiri|teema|rida|ümbrus|"
        r"nõusole|mure|hing|süda|elu|elamine|eelvalmistus|võrdlus|summa|"
        r"rekord|üles märkimine|ringhääling|raha saatmine|täitma \(dokum|"
        r"keeled|värvi|võimatu|võimalik|tasuta|ebamugav|raske|kerge|pikk|lühike|"
        r"suur|väike|hea|halb|uus|vana|must|kurb|rõõm|vihane|pettunud|"
        r"ikkagi|rahulikult|ruttamata|ainult|umbes|ka|ikka|üksi|kahekesi|kolmekesi|"
        r"mõlemad käed|parem käsi|vasak käsi|mark|postmark|käsi|karate|tehas|ehitaja|"
        r"kaaslane|vastane|partner|mälestus|meenutus|viimane rong|kõige viimane episood|"
        r"kõige viimsena|tänu|seega|seetõttu|hiljem|ülehomme|seoses sellega|"
        r"kõikidega koos|muideks|hetkel|viimasel ajal|miks|kuni|ise)\b"
    )
    if re.search(false_estonian, est, re.IGNORECASE) and not verbal_construction:
        return False

    if verbal_construction:
        return True

    verbal_estonian = bool(re.search(
        r"(?:olema|olev|olevat|tegema|teha|minema|minna|tulema|tulla|käima|"
        r"saama|võima|peama|pidama|jääma|vajama|tundma|teadma|nägema|kuulma|"
        r"rääkima|ütlema|lugema|kirjutama|õppima|küsima|mõtlema|otsima|leidma|"
        r"ostma|müüma|maksma|sööma|jooma|magama|töötama|seisma|istuma|põgenema|"
        r"surema|sündima|abielluma|armastama|vihkama|kartma|looma|muutma|vahetama|"
        r"näitama|seletama|kontrollima|kasutama|hakkama|lõppema|alustama|lõpetama|"
        r"koristama|pesema|kuivama|tooma|viima|võtta|panema|panna|siirduma|"
        r"[\wäöõü]+(?:ma|da|ta)\b)",
        est,
    ))
    return verbal_estonian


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

    deduped: dict[tuple[str, str], dict[str, object]] = {}
    for card in cards:
        key = (str(card["kanji"]), str(card["reading"]))
        existing = deduped.get(key)
        particles = str(card["particles"])
        if existing is None:
            deduped[key] = {**card, "particles": particles}
            continue

        estonian_meanings = [meaning.strip() for meaning in re.split(r"[;；]", str(existing["estonian"])) if meaning.strip()]
        estonian = str(card["estonian"]).strip()
        if estonian and estonian not in estonian_meanings:
            estonian_meanings.append(estonian)
        existing["estonian"] = "; ".join(estonian_meanings)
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

    particle_overrides = {
        ("違う", "ちがう"): "～と (erinema); ～が (vale olema)",
        ("選ぶ", "えらぶ"): "を",
        ("込む", "こむ"): "が",
        ("脱ぐ", "ぬぐ"): "を",
        ("淹れる", "いれる"): "を",
        ("生まれる", "うまれる"): "が",
        ("かぎをかける", "かぎをかける"): "に",
        ("足りる", "たりる"): "が",
        ("慣れる", "なれる"): "に",
        ("お祈りする", "おいのりする"): "に",
        ("就職する", "しゅうしょくする"): "firmasse に",
    }
    for card in deduped.values():
        key = (str(card["kanji"]), str(card["reading"]))
        if key in particle_overrides:
            card["particles"] = particle_overrides[key]

    manual_key = ("お祈りする", "おいのりする")
    if manual_key not in deduped:
        deduped[manual_key] = {
            "kanji": "お祈りする",
            "reading": "おいのりする",
            "estonian": "palvetama",
            "particles": "に",
            "sources": "Manual",
        }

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

    with (ROOT / "all_verbs.csv").open("w", encoding="utf-8-sig", newline="") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["id", "japanese", "reading", "estonian", "particles", "sources"])
        for index, card in enumerate(deduped.values(), start=1):
            writer.writerow([
                index,
                card["kanji"],
                card["reading"],
                card["estonian"],
                card["particles"],
                card["sources"],
            ])

    print(f"Source verb candidates: {len(cards)}")
    print(f"Deduplicated cards: {len(deduped)}")
    print(f"Duplicates removed: {len(cards) - len(deduped)}")


if __name__ == "__main__":
    main()
