"""Vaka kayıtlarını config.yaml'daki şablonlarla model istem metinlerine çeviren fonksiyonlar."""


def ablative(name: str, cfg: dict) -> str:
    """İsmin config'deki ayrılma hali biçimini döndürür; sözlükte yoksa açık bir hata verir."""
    names = cfg["names"]
    if name not in names:
        raise KeyError(
            f"'{name}' isminin ayrılma hali config.yaml'daki names sözlüğünde yok; "
            f'önce oraya ekleyin (ör. {name}: "{name}\'den").'
        )
    return names[name]


def render_clue(x: str, y: str, lang: str, condition: str, cfg: dict) -> str:
    """[x, y] ipucunu ("x, y'den önce geldi") verilen dil ve koşulun kalıbıyla tek cümle yazar."""
    template = cfg["prompts"]["clue_templates"][lang][condition]
    # Ayrılma hali yalnızca Türkçede gerekir; EN metinlerde bilinmeyen isim yine de hata versin.
    return template.format(X=x, Y=y, Y_den=ablative(y, cfg))


def render_question(case: dict, lang: str, cfg: dict) -> str:
    """Vakanın soru satırını yazar; üç koşulda da aynıdır."""
    q1, q2 = case["question"]
    return cfg["prompts"]["question"][lang].format(Q1=q1, Q2=q2, Q2_den=ablative(q2, cfg))


def render_user(case: dict, lang: str, condition: str, cfg: dict) -> str:
    """Kullanıcı mesajını yazar: ipuçları tek paragraf, ardından soru satırı ve cevap satırı."""
    prompts = cfg["prompts"]
    # İpuçlarının sırası vaka kaydındaki sıradır; koşullar arasında değişmez.
    clues = prompts["clue_sep"].join(
        render_clue(x, y, lang, condition, cfg) for x, y in case["clues"]
    )
    # Soru ve cevap satırı üç koşulda da aynıdır; yalnızca ipucu kalıbı değişir.
    lines = [clues, render_question(case, lang, cfg), prompts["answer_cue"][lang]]
    return prompts["user_sep"].join(lines)


def gold_label(answer: str, lang: str, cfg: dict) -> str:
    """Türkçe cevap etiketini, labels listelerinin sırasına göre istenen dile çevirir."""
    labels = cfg["labels"]
    return labels[lang][labels["tr"].index(answer)]


def render_case(case: dict, cfg: dict) -> list[dict]:
    """Bir vakanın 6 metin kaydını (dil tr, en × koşul A, B, C) üretir."""
    prompts = cfg["prompts"]
    rows = []
    for lang in prompts["langs"]:
        for condition in prompts["conditions"]:
            rows.append(
                {
                    "prompt_id": f"{case['id']}-{lang}-{condition}",
                    "case_id": case["id"],
                    "lang": lang,
                    "condition": condition,
                    "system": prompts["system"][lang],
                    "user": render_user(case, lang, condition, cfg),
                    "gold": gold_label(case["answer"], lang, cfg),
                }
            )
    return rows


def render_all(cases: list[dict], cfg: dict) -> list[dict]:
    """Bütün vakaların metin kayıtlarını vaka, dil, koşul sırasıyla tek listede döndürür."""
    return [row for case in cases for row in render_case(case, cfg)]
