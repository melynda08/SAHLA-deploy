"""Fixed user-facing texts of the AI module, written by the team, never by the model.
Darija is in Arabic script (contract: Language). TODO team: native Darija review.
"""

# Shown instead of the model's text whenever the answer is out of scope: the code decides, not the AI.
OUT_OF_SCOPE = {
    "fr": "Je n'ai pas cette information dans la liste officielle. Merci de vous renseigner au guichet.",
    "ar": "لا تتوفر لدي هذه المعلومة في القائمة الرسمية. يرجى الاستفسار لدى الشباك.",
    "darija": "ما عنديش هاد المعلومة في القائمة الرسمية. اسقسي في الشباك من فضلك.",
}

# Shown when the question does not say which procedure and the catalog has several:
# the code lists the catalog titles after this text, the AI does not guess.
WHICH_PROCEDURE = {
    "fr": "Pour quelle démarche ? Je peux vous aider pour :",
    "ar": "عن أي إجراء تسأل؟ يمكنني مساعدتك في:",
    "darija": "على واش من إجراء راك تسقسي؟ نقدر نعاونك في:",
}

ERROR_MESSAGES = {
    "ai_timeout": {
        "fr": "L'assistant met trop de temps à répondre. Réessayez.",
        "ar": "استغرق المساعد وقتًا طويلًا للرد. حاول مرة أخرى.",
        "darija": "المساعد طوّل باش يجاوب. عاود جرب.",
    },
    "ai_unavailable": {
        "fr": "L'assistant est indisponible pour le moment. Réessayez.",
        "ar": "المساعد غير متاح حاليًا. حاول مرة أخرى.",
        "darija": "المساعد ماراهش خدام دروك. عاود جرب.",
    },
    "ai_invalid_response": {
        "fr": "L'assistant n'a pas pu répondre correctement. Réessayez.",
        "ar": "لم يتمكن المساعد من الرد بشكل صحيح. حاول مرة أخرى.",
        "darija": "المساعد ما قدرش يجاوب مليح. عاود جرب.",
    },
    "rate_limited": {
        "fr": "Trop de demandes. Patientez quelques secondes puis réessayez.",
        "ar": "طلبات كثيرة. انتظر بضع ثوانٍ ثم حاول مرة أخرى.",
        "darija": "بزاف الطلبات. استنى شوية وعاود جرب.",
    },
    "validation_error": {
        "fr": "La demande n'est pas valide.",
        "ar": "الطلب غير صالح.",
        "darija": "الطلب ماشي صحيح.",
    },
    "file_too_large": {
        "fr": "L'enregistrement est trop long (2 Mo maximum).",
        "ar": "التسجيل طويل جدًا (2 ميغابايت كحد أقصى).",
        "darija": "التسجيل طويل بزاف (2 ميغا ماكسيموم).",
    },
    "demo_mode_live_unavailable": {
        "fr": "Analyse IA en direct indisponible en mode démo.",
        "ar": "التحليل المباشر بالذكاء الاصطناعي غير متاح في وضع العرض.",
        "darija": "التحليل المباشر ماكانش في وضع الديمو.",
    },
    "internal_error": {
        "fr": "Une erreur est survenue. Réessayez.",
        "ar": "حدث خطأ. حاول مرة أخرى.",
        "darija": "صرات مشكلة. عاود جرب.",
    },
}
