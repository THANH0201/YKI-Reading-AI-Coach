import re
from pathlib import Path


WRITING_README = Path(__file__).with_name("README.md")

STRUCTURE_GROUPS = (
    "Mielipiteen ilmaiseminen",
    "Perusteleminen",
    "Tekstin jäsentäminen",
    "Hyödyt ja haitat",
    "Esimerkit ja kokemukset",
    "Pyytäminen ja kysyminen",
    "Valittaminen",
    "Ehdottaminen ja suunnitteleminen",
    "Pahoittelu ja selittäminen",
    "Lopettaminen ja yhteenveto",
)


def load_writing_samples() -> list[dict]:
    text = WRITING_README.read_text(encoding="utf-8")
    pattern = re.compile(
        r"Ngày\s+(?P<number>\d+):\s*(?P<title>[^\n]+)\n\n"
        r"Chủ đề:\s*(?P<topic>[^\n]+)\n+"
        r"(?P<sample>.*?)(?=\nNgày\s+\d+:|\nPHẦN\s+\d+:|\Z)",
        re.DOTALL,
    )
    samples = []
    for match in pattern.finditer(text):
        number = int(match.group("number"))
        sample = match.group("sample").strip()
        if not sample:
            continue
        samples.append(
            {
                "number": number,
                "title": match.group("title").strip(),
                "topic": match.group("topic").strip(),
                "sample": sample,
            }
        )
    return samples


def load_sentence_structures() -> list[dict]:
    text = WRITING_README.read_text(encoding="utf-8")
    structures = []
    for match in re.finditer(
        r"^(\d+)\t([^\t\n]+)\t([^\n]+)$",
        text,
        re.MULTILINE,
    ):
        number = int(match.group(1))
        if not 1 <= number <= 100:
            continue
        structures.append(
            {
                "number": number,
                "structure": match.group(2).strip(),
                "meaning": match.group(3).strip(),
                "group": STRUCTURE_GROUPS[(number - 1) // 10],
            }
        )
    structures.sort(key=lambda item: item["number"])
    return structures


def make_fill_exercise(structure: str) -> tuple[str, str]:
    structure = structure.strip()
    if "..." in structure:
        answer = structure.replace("...", "").strip()
        if not answer:
            answer = "..."
        return f"{answer} ___", answer

    return "___", structure
