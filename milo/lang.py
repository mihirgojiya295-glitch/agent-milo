"""Language detection + localised replies for Agent Milo.

Coverage, honestly:
- Script detection for 20+ writing systems (Devanagari=Hindi/Marathi,
  Gujarati, Bengali, Tamil, Telugu, Kannada, Malayalam, Punjabi, Odia,
  Arabic/Urdu, Cyrillic, Greek, Hebrew, Thai, Hangul, Hiragana/Katakana,
  Han, Armenian, Georgian, Ethiopic, Sinhala, Myanmar, Khmer, Lao...).
- Roman-script detection for English, Hinglish (Roman Hindi), Roman
  Gujarati, Spanish, French, German, Portuguese, Indonesian via lexicons.
- Full localised reply templates for English, Hindi, Hinglish, Gujarati.
  For other languages Milo localises the framing where possible and, when
  an LLM key is configured, instructs the model to reply fully in the
  detected language. Offline KB content itself is English, so non-English
  answers carry a localised intro + the English source text (labelled).
"""
from __future__ import annotations
import re

SCRIPTS = [
    ("gu", "Gujarati", r"[\u0A80-\u0AFF]"), ("hi", "Hindi", r"[\u0900-\u097F]"),
    ("bn", "Bengali", r"[\u0980-\u09FF]"), ("pa", "Punjabi", r"[\u0A00-\u0A7F]"),
    ("ta", "Tamil", r"[\u0B80-\u0BFF]"), ("te", "Telugu", r"[\u0C00-\u0C7F]"),
    ("kn", "Kannada", r"[\u0C80-\u0CFF]"), ("ml", "Malayalam", r"[\u0D00-\u0D7F]"),
    ("or", "Odia", r"[\u0B00-\u0B7F]"), ("si", "Sinhala", r"[\u0D80-\u0DFF]"),
    ("ur", "Urdu", r"[\u0600-\u06FF]"), ("ru", "Russian", r"[\u0400-\u04FF]"),
    ("el", "Greek", r"[\u0370-\u03FF]"), ("he", "Hebrew", r"[\u0590-\u05FF]"),
    ("th", "Thai", r"[\u0E00-\u0E7F]"), ("ko", "Korean", r"[\uAC00-\uD7AF]"),
    ("ja", "Japanese", r"[\u3040-\u30FF]"), ("zh", "Chinese", r"[\u4E00-\u9FFF]"),
    ("hy", "Armenian", r"[\u0530-\u058F]"), ("ka", "Georgian", r"[\u10A0-\u10FF]"),
    ("am", "Amharic", r"[\u1200-\u137F]"), ("my", "Burmese", r"[\u1000-\u109F]"),
    ("km", "Khmer", r"[\u1780-\u17FF]"), ("lo", "Lao", r"[\u0E80-\u0EFF]"),
]
LEXICONS = {
    "hinglish": set("kya hai hain kaise karo karna mujhe mera meri tum aap batao samjhao chahiye nahi haan bhai yaar accha theek kab kahan kyun kaun kitna banao likho padho dekho suno bolo naam kaam paisa ghar dost kal aaj abhi phir bhi toh matlab wala wali hoga hota hoti gaya gayi raha rahi kar raha".split()),
    "gu-roman": set("kem cho shu chhe mane maru taru tamaru bolo kaho samjavo joiye nathi haa bhai saras thik kyare kyaan kem kon ketlu banavo lakho vancho juo sambhlo naam kaam paisa ghar mitra kale aaje hamna pachhi pan to etle valo vali thashe hoy chhu chhiye".split()),
    "es": set("hola gracias que como estas por favor quiero necesito donde cuando porque".split()),
    "fr": set("bonjour merci comment allez vous je veux merci beaucoup ou quand pourquoi".split()),
    "de": set("hallo danke wie geht es ich moechte bitte wo wann warum".split()),
    "pt": set("ola obrigado como voce esta eu quero por favor onde quando porque".split()),
    "id": set("halo terima kasih apa kabar saya mau tolong dimana kapan mengapa".split()),
}
NAMES = {"en": "English", "hinglish": "Hinglish", "gu-roman": "Gujarati (Roman)",
         "es": "Spanish", "fr": "French", "de": "German", "pt": "Portuguese", "id": "Indonesian"}

def detect(text: str) -> dict:
    counts = [(len(re.findall(pat, text)), code, name) for code, name, pat in SCRIPTS]
    counts.sort(reverse=True)
    if counts and counts[0][0] >= 2:
        n, code, name = counts[0]
        return {"code": code, "name": name, "script": True, "confidence": round(min(1.0, n / max(len(text), 1) * 2), 2)}
    words = re.findall(r"[a-z']+", text.lower())
    strong = {"hinglish": {"bhai", "yaar", "kya", "samjhao", "batao", "chahiye"},
              "gu-roman": {"kem", "shu", "samjavo", "joiye", "chhe"}}
    scores = {code: sum((2 if w in strong.get(code, set()) else 1) for w in words if w in lex)
              for code, lex in LEXICONS.items()}
    best = max(scores, key=scores.get) if scores else "en"
    if scores.get(best, 0) >= 2 or (scores.get(best, 0) == 1 and len(words) <= 4):
        return {"code": best, "name": NAMES[best], "script": False,
                "confidence": round(scores[best] / max(len(words), 1), 2)}
    return {"code": "en", "name": "English", "script": False, "confidence": 0.6}

# Hinglish/Roman-Gujarati question words -> English, so KB search still works.
QUERY_MAP = {"kya": "", "hai": "", "hain": "", "kaise": "how", "kyun": "why", "kab": "when",
             "kahan": "where", "kaun": "who", "kitna": "how much", "batao": "", "samjhao": "explain",
             "banao": "make", "likho": "write", "shu": "", "chhe": "", "kem": "how", "kyare": "when",
             "kyaan": "where", "kon": "who", "ketlu": "how much", "kaho": "", "samjavo": "explain",
             "banavo": "make", "lakho": "write", "mujhe": "", "mane": "", "chahiye": "want", "joiye": "want"}
def normalise_query(text: str) -> str:
    return " ".join(QUERY_MAP.get(w, w) for w in re.findall(r"[a-z0-9+#]+", text.lower())).strip()

PHRASES = {
 "en": {"greet": "Hello! I'm Milo, your AI agent. Ask me anything, ask for code, an image, or a video.",
        "identity": "I'm Agent Milo — an AI agent that answers questions, writes and explains code, calculates, searches a local knowledge base, remembers facts, and creates images/videos (real AI generation with a provider key, local placeholder media offline).",
        "unknown": "I don't have that in my local knowledge base yet. Try rephrasing, or set an LLM API key (see README) and I'll answer with a full language model.",
        "source_intro": "Here's what I found", "image": "Image ready", "video": "Video ready",
        "placeholder": "This is a local placeholder (no provider key set) — set the API key in README for real AI generation."},
 "hi": {"greet": "नमस्ते! मैं Milo हूँ, आपका AI agent। मुझसे कुछ भी पूछिए, code, image या video बनवाइए।",
        "identity": "मैं Agent Milo हूँ — सवालों के जवाब देता हूँ, code लिखता और समझाता हूँ, calculation करता हूँ, local knowledge base खोजता हूँ, बातें याद रखता हूँ, और image/video बनाता हूँ (provider key के साथ असली AI generation, offline local placeholder)।",
        "unknown": "यह जानकारी अभी मेरे local knowledge base में नहीं है। सवाल दूसरे शब्दों में पूछिए, या LLM API key लगाइए (README देखें) तो मैं पूरे language model से जवाब दूँगा।",
        "source_intro": "मुझे यह मिला (source English में है)", "image": "Image तैयार है", "video": "Video तैयार है",
        "placeholder": "यह local placeholder है (provider key नहीं लगी) — असली AI generation के लिए README में API key लगाएँ।"},
 "hinglish": {"greet": "Hello bro! Main Milo hu, tumhara AI agent. Kuch bhi poochho, code, image ya video banwao.",
        "identity": "Main Agent Milo hu — sawalon ke jawab deta hu, code likhta aur samjhata hu, calculation karta hu, local knowledge base search karta hu, baatein yaad rakhta hu, aur image/video banata hu (provider key ke saath real AI generation, offline local placeholder).",
        "unknown": "Ye info abhi mere local knowledge base me nahi hai bro. Sawal dusre words me poochho, ya LLM API key lagao (README dekho) to full language model se jawab dunga.",
        "source_intro": "Mujhe ye mila", "image": "Image ready hai", "video": "Video ready hai",
        "placeholder": "Ye local placeholder hai (provider key nahi lagi) — real AI generation ke liye README me API key lagao."},
 "gu": {"greet": "નમસ્તે! હું Milo છું, તમારો AI agent. મને કંઈ પણ પૂછો, code, image કે video બનાવડાવો.",
        "identity": "હું Agent Milo છું — પ્રશ્નોના જવાબ આપું છું, code લખું અને સમજાવું છું, calculation કરું છું, local knowledge base શોધું છું, વાતો યાદ રાખું છું, અને image/video બનાવું છું (provider key સાથે સાચું AI generation, offline local placeholder).",
        "unknown": "આ માહિતી હજી મારા local knowledge base માં નથી. પ્રશ્ન બીજા શબ્દોમાં પૂછો, અથવા LLM API key લગાવો (README જુઓ) તો હું full language model થી જવાબ આપીશ.",
        "source_intro": "મને આ મળ્યું (source English માં છે)", "image": "Image તૈયાર છે", "video": "Video તૈયાર છે",
        "placeholder": "આ local placeholder છે (provider key નથી) — સાચા AI generation માટે README માં API key લગાવો."},
 "gu-roman": {"greet": "Kem cho! Hu Milo chhu, tamaro AI agent. Mane kai pan puchho, code, image ke video banavdavo.",
        "identity": "Hu Agent Milo chhu — prashno na jawab aapu chhu, code lakhu ane samjavu chhu, calculation karu chhu, local knowledge base shodhu chhu, vato yaad rakhu chhu, ane image/video banavu chhu (provider key sathe sachu AI generation, offline local placeholder).",
        "unknown": "Aa mahiti haji mara local knowledge base ma nathi. Prashn bija shabdo ma puchho, athva LLM API key lagavo (README juo) to hu full language model thi jawab aapish.",
        "source_intro": "Mane aa malyu", "image": "Image taiyar chhe", "video": "Video taiyar chhe",
        "placeholder": "Aa local placeholder chhe (provider key nathi) — sacha AI generation mate README ma API key lagavo."},
}
def phrase(code: str, key: str) -> str:
    return PHRASES.get(code, PHRASES["en"]).get(key, PHRASES["en"][key])
