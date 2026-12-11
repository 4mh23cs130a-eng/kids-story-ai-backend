import re

from app.services.cloudflare_service import run_cloudflare_model


SCENE_LABELS = {
    "English": "Scene",
    "Hindi": "दृश्य",
    "Kannada": "ದೃಶ್ಯ",
    "Tamil": "காட்சி",
    "Telugu": "సన్నివేశం",
    "Malayalam": "രംഗം",
    "Bengali": "দৃশ্য",
    "Marathi": "दृश्य",
    "Gujarati": "દૃશ્ય",
    "Punjabi": "ਦ੍ਰਿਸ਼",
    "Urdu": "منظر",
    "Spanish": "Escena",
    "French": "Scène",
    "German": "Szene",
    "Portuguese": "Cena",
    "Arabic": "المشهد",
    "Chinese (Simplified)": "场景",
    "Japanese": "シーン",
}


# ✅ STORY GENERATION
def generate_story(name, age, theme, moral, language):
    scene_label = SCENE_LABELS.get(language, SCENE_LABELS["English"])
    scene_headings = ", ".join(
        f"{scene_label} {number}:" for number in range(1, 6)
    )

    prompt = f"""
    Write the entire story in {language}, using its natural writing system.
    This includes all narration, dialogue, and scene headings. Do not mix in
    English. Keep the character's name as provided.
    Write an original children's story with exactly five scenes.
    Main character: {name}, age {age}.
    Theme: {theme}.
    Moral: {moral}.

    Write each scene as a short paragraph of natural, complete sentences, like a
    story being read aloud to a child. The five scenes must form one continuous
    story: each scene picks up exactly where the previous scene ended, keeping
    the same characters, timeline, and events. Do not restart the story or
    introduce unrelated adventures in later scenes.
    Start each paragraph with exactly one of these headings, written exactly
    as shown: {scene_headings} Use transitions so the paragraphs flow naturally
    when read one after another.

    Output only the story. Do not write code, variable assignments, objects,
    JSON, console.log statements, template literals, markdown, or explanations.
    Do not repeat the character details as structured data; use them naturally
    in the story.
    """

    result = run_cloudflare_model(
        "@cf/meta/llama-3.1-8b-instruct",
        {"prompt": prompt},
    )
    story = result.get("response")
    if not isinstance(story, str) or not story.strip():
        raise RuntimeError("Cloudflare Workers AI returned an empty story.")
    return story


# ✅ SCENE EXTRACTION (SEPARATE FUNCTION)
def extract_scenes(story_text: str, language: str = "English"):
    """Extract localized scene headings, falling back to sentence splitting."""
    scenes = []

    scene_label = SCENE_LABELS.get(language, SCENE_LABELS["English"])
    pattern = (
        rf"{re.escape(scene_label)}\s*[1-5]\s*[:\-]\s*"
        rf"(.*?)(?={re.escape(scene_label)}\s*[1-5]\s*[:\-]|$)"
    )
    matches = re.findall(pattern, story_text, re.DOTALL | re.IGNORECASE)

    if not matches and scene_label != SCENE_LABELS["English"]:
        english_pattern = r"Scene\s*[1-5]\s*[:\-]\s*(.*?)(?=Scene\s*[1-5]\s*[:\-]|$)"
        matches = re.findall(english_pattern, story_text, re.DOTALL | re.IGNORECASE)

    if matches:
        for match in matches:
            cleaned = match.strip()
            if cleaned:
                scenes.append(cleaned)

    # Fallback: split by sentences if no scenes found
    if not scenes:
        sentences = story_text.split(".")
        scenes = [s.strip() for s in sentences if len(s.strip()) > 20]
        scenes = scenes[:5]

    return scenes

def split_story_into_scenes(story: str):
    sentences = story.split(".")
    scenes = [s.strip() for s in sentences if len(s.strip()) > 20]
    return scenes[:4]  # max 4 panels
