"""Deterministic citizen-facing validation messages (no AI translation)."""

BASE_MESSAGES = {
    "ok": {
        "fr": "Document conforme aux règles vérifiées.",
        "ar": "الوثيقة مطابقة للشروط التي تم التحقق منها.",
        "darija": "الوثيقة راهي مطابقة للشروط لي تحققنا منها.",
    },
    "missing": {
        "fr": "Ce document est manquant.",
        "ar": "هذه الوثيقة غير موجودة.",
        "darija": "هذي الوثيقة ما راهيش موجودة.",
    },
    "unreadable": {
        "fr": "Le document n’est pas suffisamment lisible. Veuillez fournir une nouvelle copie.",
        "ar": "الوثيقة غير واضحة بما يكفي. يرجى تقديم نسخة جديدة.",
        "darija": "الوثيقة ما تبانش مليح، عاود صوّرها ولا قدّم نسخة أوضح.",
    },
    "expired": {
        "fr": "Ce document a dépassé sa date de validité.",
        "ar": "انتهت صلاحية هذه الوثيقة.",
        "darija": "صلاحية هذي الوثيقة راهي فاتت.",
    },
    "too_old": {
        "fr": "Ce document est trop ancien pour cette démarche.",
        "ar": "هذه الوثيقة قديمة أكثر من المدة المسموح بها لهذا الإجراء.",
        "darija": "هذي الوثيقة قديمة بزاف بالنسبة لهاذ الإجراء.",
    },
    "needs_human_check": {
        "fr": "Une information doit être vérifiée par un agent. Cela ne bloque pas automatiquement le dossier.",
        "ar": "توجد معلومة تحتاج إلى مراجعة الموظف. هذا لا يمنع الملف تلقائياً.",
        "darija": "كاينة معلومة لازم الموظف يتأكد منها. هذي وحدها ما تحبسش الملف.",
    },
}

REASON_MESSAGES = {
    "name_variant": {
        "fr": "L’orthographe du nom diffère d’un document à l’autre ; un agent doit vérifier.",
        "ar": "توجد اختلافات في كتابة الاسم بين الوثائق، ويجب على الموظف التحقق منها.",
        "darija": "كتابة الاسم مختلفة بين الوثائق، لازم الموظف يتأكد.",
    },
    "name_mismatch": {
        "fr": "Le nom extrait ne correspond pas au nom du dossier ; vérification humaine nécessaire.",
        "ar": "الاسم المستخرج لا يطابق اسم الملف؛ يلزم التحقق من طرف الموظف.",
        "darija": "الاسم لي تقرا ما يطابقش اسم الملف، لازم الموظف يراجع.",
    },
    "date_unparseable": {
        "fr": "Une date n’a pas pu être lue avec certitude ; aucune date n’a été devinée.",
        "ar": "تعذر قراءة أحد التواريخ بثقة، ولم يتم تخمين أي تاريخ.",
        "darija": "ما قدرناش نقراو التاريخ بالثقة اللازمة، وما خمّنا حتى تاريخ.",
    },
    "required_field_missing": {
        "fr": "Une information obligatoire est absente du document.",
        "ar": "معلومة إلزامية غير موجودة في الوثيقة.",
        "darija": "كاينة معلومة ضرورية ناقصة من الوثيقة.",
    },
    "low_confidence": {
        "fr": "La lecture automatique manque de confiance et doit être vérifiée.",
        "ar": "درجة الثقة في القراءة الآلية منخفضة وتحتاج إلى التحقق.",
        "darija": "القراءة الآلية ما كانتش واثقة كفاية ولازم تتراجع.",
    },
    "duplicate_document": {
        "fr": "Plusieurs documents du même type ont été fournis ; un agent doit vérifier le doublon.",
        "ar": "تم تقديم عدة وثائق من نفس النوع؛ يجب على الموظف التحقق من التكرار.",
        "darija": "تقدمو عدة وثائق من نفس النوع، لازم الموظف يتأكد من التكرار.",
    },
    "requirement_to_verify": {
        "fr": "La règle administrative associée n’a pas encore été vérifiée officiellement.",
        "ar": "الشرط الإداري المرتبط بهذه الوثيقة لم يتم التحقق منه رسمياً بعد.",
        "darija": "الشرط الإداري تاع هذي الوثيقة مازال ما تحققناش منو رسمياً.",
    },
}


def localized_message(result: str, reasons: list[str] | None = None) -> dict[str, str | None]:
    """Return contract LocalizedText with deterministic, reason-specific details."""
    if result not in BASE_MESSAGES:
        raise ValueError(f"Unsupported verdict result: {result}")
    message = dict(BASE_MESSAGES[result])
    for reason in dict.fromkeys(reasons or []):
        detail = REASON_MESSAGES.get(reason)
        if detail:
            for language in ("fr", "ar", "darija"):
                message[language] += " " + detail[language]
    return message
