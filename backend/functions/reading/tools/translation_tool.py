import json
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from backend.functions.reading.repositories.vocabulary_repository import (
    VocabularyRepository,
)


def translate_finnish_to_english(phrase: str):
    return _translate_finnish(phrase, "en")


def translate_finnish_to_vietnamese(phrase: str):
    return _translate_finnish(phrase, "vi")


def _translate_finnish(phrase: str, target_language: str) -> dict:
    cached = VocabularyRepository.get_translation(
        phrase,
        target_language=target_language,
    )
    if cached:
        return {
            "phrase": cached["phrase"],
            "translation": cached["translation"],
            "cached": True,
        }

    url = "https://api.mymemory.translated.net/get?" + urlencode(
        {"q": phrase, "langpair": f"fi|{target_language}"}
    )

    try:
        request = Request(url, headers={"User-Agent": "YKI-Reading-AI-Coach"})

        with urlopen(request, timeout=8) as response:
            result = json.load(response)

    except (URLError, TimeoutError, json.JSONDecodeError):
        return {"error": "Translation service unavailable."}

    try:
        translated_text = result["responseData"]["translatedText"]
    except (KeyError, TypeError):
        return {"error": "Translation service returned an invalid response."}
    if not isinstance(translated_text, str) or not translated_text.strip():
        return {"error": "Translation service returned an empty translation."}

    VocabularyRepository.save_translation(
        phrase,
        translated_text,
        "MyMemory",
        target_language=target_language,
    )

    return {"phrase": phrase, "translation": translated_text}
