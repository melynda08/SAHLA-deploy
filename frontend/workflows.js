(() => {
  const sahla = window.SAHLA;
  const languageText = {
    fr: {
      startFile: "Créer un dossier", officerPortal: "Espace agent", readScreen: "Lire l’écran", readAloud: "Lire à voix haute", citizenEyebrow: "Espace citoyen",
      caseFlowTitle: "Préparez votre dossier", caseFlowIntro: "Choisissez une démarche pour commencer. Votre code de dossier reste sur cet appareil.",
      resumeCase: "Reprendre mon dossier", procedure: "Démarche", chooseProcedure: "Choisissez une démarche", nameLatin: "Nom (alphabet latin)",
      nameArabic: "Nom en arabe (facultatif)", createCase: "Créer mon dossier", creatingCase: "Création du dossier…", yourCase: "Votre dossier",
      clearCase: "Effacer ce dossier", statusDraft: "En préparation", statusComplete: "Complet", statusSentBack: "Pièces à compléter",
      statusValidated: "Validé", checklistTitle: "Liste des pièces", checklistHint: "Les exigences non vérifiées sont signalées.",
      refresh: "Actualiser", documentsTitle: "Mes documents", documentsHint: "Ajoutez de 1 à 10 pages du même document.",
      tryDemo: "Essayer les documents de démonstration", uploadLabel: "Choisir ou photographier des pages",
      uploadHint: "PDF, JPEG, PNG ou WEBP · maximum 10 Mo par fichier", upload: "Téléverser et analyser", selectingFiles: "fichier(s) sélectionné(s)",
      uploading: "Téléversement", analyzing: "Analyse en cours", done: "Analysé", failed: "Échec", rejected: "Refusé",
      retry: "Réessayer l’analyse", removeDocument: "Retirer", caseLabel: "Dossier", emptyDocs: "Aucun document ajouté.", fileCountError: "Choisissez de 1 à 10 fichiers pour un document.",
      fileSizeError: "Chaque fichier doit faire au maximum 10 Mo.", fileTypeError: "Format non pris en charge. Ajoutez un PDF, JPEG, PNG ou WEBP.",
      tooManyDocs: "Un dossier peut contenir au maximum 15 documents.", uploadError: "Le téléversement a échoué. Vos fichiers sont toujours sélectionnés : vous pouvez réessayer.",
      verdictTitle: "État du dossier", verdictEmpty: "Ajoutez un document pour commencer la vérification.",
      pendingDocs: "Vérification en cours — {count} document(s) encore à analyser. Le verdict final apparaîtra ensuite.",
      finalComplete: "Vérification terminée : le dossier est complet.", finalIncomplete: "Vérification terminée : certaines pièces restent à fournir ou à corriger.",
      resultOk: "Conforme", resultMissing: "Manquant", resultExpired: "Expiré", resultTooOld: "Trop ancien",
      resultUnreadable: "Illisible", resultHuman: "À vérifier par un agent", awaitingAnalysis: "En attente d’analyse",
      toVerify: "À vérifier — information non confirmée", sourceUnavailable: "Source non indiquée",
      bringInPerson: "À apporter en personne", dossierReady: "Votre dossier est prêt", showAtCounter: "Présentez ce QR code au guichet.",
      showQr: "Afficher mon QR code", askCounter: "Demandez de l’aide au guichet.", missingList: "Liste des pièces à compléter",
      note: "Note", originalFrench: "Note originale en français", deadlinesTitle: "Échéances et rappels",
      deadlinesHint: "Consultez les dates disponibles et ajoutez-les à votre calendrier.", loadDeadlines: "Voir les échéances",
      downloadCalendar: "Ajouter à mon calendrier", noDeadlines: "Aucune échéance disponible.", signatureTitle: "Signature (optionnelle)",
      signatureHint: "Signez dans la zone, puis enregistrez votre signature.", clearSignature: "Effacer",
      saveSignature: "Enregistrer la signature", signatureSaved: "Signature enregistrée.", signatureEmpty: "Ajoutez une signature avant de l’enregistrer.",
      citizenEyebrow2: "Espace citoyen", officerEyebrow: "Espace agent", officerTitle: "Vérification au guichet",
      officerIntro: "Connectez-vous pour consulter un dossier et envoyer une liste complète des pièces manquantes.",
      logout: "Déconnexion", email: "Courriel", password: "Mot de passe", login: "Se connecter",
      loggingIn: "Connexion…", caseCode: "Code du dossier", openCase: "Ouvrir le dossier", scanQr: "Scanner un QR code",
      scanning: "Recherche du QR code…", cameraUnavailable: "La caméra ou le lecteur QR n’est pas disponible. Saisissez le code manuellement.",
      officialRequirements: "Exigences et sources", caseDocuments: "Documents et vérifications", validate: "Valider le dossier",
      sendMissing: "Envoyer la liste des pièces manquantes", validated: "Dossier validé.", missingPreviewTitle: "Préparer la liste",
      otherMissing: "Autre pièce (en français)", noteFrench: "Note en français (facultatif)", preview: "Aperçu",
      confirmSend: "Confirmer l’envoi", previewRequired: "Prévisualisez la liste avant de l’envoyer.",
      chooseAtLeastOne: "Sélectionnez au moins une pièce ou saisissez un autre document.",
      missingSent: "La liste complète a été envoyée.", needsHuman: "Vérification humaine nécessaire",
      nameMismatch: "Le nom diffère entre les documents.", dateUnparseable: "Une date n’a pas pu être confirmée.",
      fieldMissing: "Un champ requis n’a pas été trouvé.", lowConfidence: "La lecture manque de confiance.",
      duplicateDocument: "Un document semble être en double.", requirementUnverified: "L’exigence elle-même reste à vérifier.",
      nameVariant: "Le nom est écrit autrement (variante connue) : l’agent vérifiera.", checkedAtCounter: "Condition, pas un document : vérifiée au guichet.",
      field: "Champ", issueDate: "Date d’émission", expiryDate: "Date d’expiration", authority: "Autorité",
      confidence: "Confiance", readable: "Lisible", unreadable: "Illisible", yes: "Oui", no: "Non",
      imageCompressionError: "Impossible de compresser cette image. Essayez un autre fichier.",
      networkError: "Le service ne répond pas. Vérifiez la connexion et réessayez.", noCase: "Créez ou reprenez d’abord un dossier.",
      qrError: "Impossible de créer le QR code pour ce dossier.", demoError: "Impossible de charger les documents de démonstration.",
      kioskReset: "Session réinitialisée pour protéger les données de ce kiosque.", retryable: "Réessayez.",
      demoModeLiveUnavailable: "L’analyse de fichiers personnels n’est pas disponible en mode démo. Essayez les documents de démonstration.",
      invalidCase: "Code de dossier invalide.", noSource: "Source non indiquée dans le catalogue.",
      reasonTitle: "À vérifier", scannedCodeInvalid: "Ce QR code ne contient pas un code SAHLA valide.",
      noOfficerSession: "La session agent a expiré. Reconnectez-vous.",
      required: "Obligatoire", optional: "Facultatif", pendingCheck: "État non finalisé", noRequirements: "Aucune exigence n’est renseignée.",
      nameOnDocument: "Nom sur le document", documentType: "Type de document", unknown: "Inconnu", noExtraction: "Aucune donnée extraite.",
      loadingDemo: "Chargement des documents de démonstration…", noDemoDocuments: "Aucun document de démonstration disponible.",
      attachDemo: "Ajouter ce document", loadingDeadlines: "Chargement des échéances…", source: "Source",
      loginSuccess: "Connexion réussie.", openSource: "Consulter la source",
      analysisInProgress: "Attendez la fin des analyses avant d’effacer le dossier.",
      confirmClearCase: "Supprimer le dossier et ses fichiers de cet appareil et du serveur ?",
      requiredNotFinal: "En attente de vérification"
    },
    ar: {
      startFile: "إنشاء ملف", officerPortal: "فضاء الموظف", readScreen: "اقرأ الشاشة", readAloud: "اقرأ بصوت مرتفع", citizenEyebrow: "فضاء المواطن",
      caseFlowTitle: "حضّر ملفك", caseFlowIntro: "اختر إجراءً للبدء. يبقى رمز ملفك محفوظًا على هذا الجهاز.",
      resumeCase: "استئناف ملفي", procedure: "الإجراء", chooseProcedure: "اختر الإجراء", nameLatin: "الاسم بالأحرف اللاتينية",
      nameArabic: "الاسم بالعربية (اختياري)", createCase: "إنشاء ملفي", creatingCase: "جارٍ إنشاء الملف…", yourCase: "ملفك",
      clearCase: "مسح هذا الملف", statusDraft: "قيد التحضير", statusComplete: "مكتمل", statusSentBack: "يحتاج إلى استكمال",
      statusValidated: "تمت المصادقة", checklistTitle: "قائمة الوثائق", checklistHint: "المتطلبات غير المؤكدة موضحة.",
      refresh: "تحديث", documentsTitle: "وثائقي", documentsHint: "أضف من صفحة إلى 10 صفحات للوثيقة نفسها.",
      tryDemo: "تجربة وثائق تجريبية", uploadLabel: "اختر الصفحات أو التقط صورًا لها",
      uploadHint: "PDF أو JPEG أو PNG أو WEBP · الحد الأقصى 10 ميغابايت لكل ملف", upload: "رفع وتحليل",
      selectingFiles: "ملفات محددة", uploading: "جارٍ الرفع", analyzing: "جارٍ التحليل", done: "تم التحليل",
      failed: "فشل", rejected: "مرفوض", retry: "إعادة التحليل", removeDocument: "إزالة", caseLabel: "الملف", emptyDocs: "لم تتم إضافة وثائق.",
      fileCountError: "اختر من ملف واحد إلى 10 ملفات للوثيقة نفسها.", fileSizeError: "يجب ألا يتجاوز حجم كل ملف 10 ميغابايت.",
      fileTypeError: "الصيغة غير مدعومة. أضف PDF أو JPEG أو PNG أو WEBP.",
      tooManyDocs: "يمكن أن يحتوي الملف على 15 وثيقة كحد أقصى.",
      uploadError: "تعذر رفع الملفات. ما زالت محددة ويمكنك إعادة المحاولة.",
      verdictTitle: "حالة الملف", verdictEmpty: "أضف وثيقة لبدء التحقق.",
      pendingDocs: "التحقق جارٍ — ما زال تحليل {count} من الوثائق. ستظهر النتيجة النهائية بعد ذلك.",
      finalComplete: "اكتمل التحقق: الملف جاهز.", finalIncomplete: "اكتمل التحقق: توجد وثائق تحتاج إلى استكمال أو تصحيح.",
      resultOk: "مطابق", resultMissing: "ناقص", resultExpired: "منتهي الصلاحية", resultTooOld: "قديم",
      resultUnreadable: "غير مقروء", resultHuman: "يحتاج إلى مراجعة الموظف", awaitingAnalysis: "في انتظار التحليل",
      toVerify: "يحتاج إلى التحقق — المعلومة غير مؤكدة", sourceUnavailable: "المصدر غير مذكور",
      bringInPerson: "وثائق يجب إحضارها شخصيًا", dossierReady: "ملفك جاهز", showAtCounter: "اعرض رمز QR في الشباك.",
      showQr: "عرض رمز QR", askCounter: "اطلب المساعدة في الشباك.", missingList: "قائمة الوثائق المطلوبة",
      note: "ملاحظة", originalFrench: "الملاحظة الأصلية بالفرنسية", deadlinesTitle: "المواعيد والتذكيرات",
      deadlinesHint: "اطّلع على المواعيد المتاحة وأضفها إلى التقويم.", loadDeadlines: "عرض المواعيد",
      downloadCalendar: "إضافة إلى التقويم", noDeadlines: "لا توجد مواعيد متاحة.", signatureTitle: "التوقيع (اختياري)",
      signatureHint: "وقّع في المساحة ثم احفظ توقيعك.", clearSignature: "مسح",
      saveSignature: "حفظ التوقيع", signatureSaved: "تم حفظ التوقيع.", signatureEmpty: "أضف توقيعًا قبل الحفظ.",
      citizenEyebrow2: "فضاء المواطن", officerEyebrow: "فضاء الموظف", officerTitle: "التحقق في الشباك",
      officerIntro: "سجّل الدخول للاطلاع على ملف وإرسال قائمة كاملة بالوثائق الناقصة.",
      logout: "تسجيل الخروج", email: "البريد الإلكتروني", password: "كلمة المرور", login: "تسجيل الدخول",
      loggingIn: "جارٍ تسجيل الدخول…", caseCode: "رمز الملف", openCase: "فتح الملف", scanQr: "مسح رمز QR",
      scanning: "جارٍ البحث عن رمز QR…", cameraUnavailable: "الكاميرا أو قارئ QR غير متاح. أدخل الرمز يدويًا.",
      officialRequirements: "المتطلبات والمصادر", caseDocuments: "الوثائق والتحقق", validate: "المصادقة على الملف",
      sendMissing: "إرسال قائمة الوثائق الناقصة", validated: "تمت المصادقة على الملف.", missingPreviewTitle: "إعداد القائمة",
      otherMissing: "وثيقة أخرى (بالفرنسية)", noteFrench: "ملاحظة بالفرنسية (اختياري)", preview: "معاينة",
      confirmSend: "تأكيد الإرسال", previewRequired: "عاين القائمة قبل إرسالها.",
      chooseAtLeastOne: "اختر وثيقة واحدة على الأقل أو اكتب اسم وثيقة أخرى.",
      missingSent: "تم إرسال القائمة الكاملة.", needsHuman: "تحتاج إلى مراجعة الموظف",
      nameMismatch: "الاسم مختلف بين الوثائق.", dateUnparseable: "تعذر تأكيد أحد التواريخ.",
      fieldMissing: "لم يتم العثور على حقل مطلوب.", lowConfidence: "درجة الثقة في القراءة منخفضة.",
      duplicateDocument: "قد تكون الوثيقة مكررة.", requirementUnverified: "المتطلب نفسه بحاجة إلى التحقق.",
      nameVariant: "الاسم مكتوب بطريقة أخرى معروفة: سيتحقق منه الموظف.", checkedAtCounter: "شرط وليس وثيقة: يتحقق منه الموظف في الشباك.",
      field: "الحقل", issueDate: "تاريخ الإصدار", expiryDate: "تاريخ الانتهاء", authority: "الجهة",
      confidence: "الثقة", readable: "مقروء", unreadable: "غير مقروء", yes: "نعم", no: "لا",
      imageCompressionError: "تعذر ضغط هذه الصورة. جرّب ملفًا آخر.",
      networkError: "الخدمة لا تستجيب. تحقق من الاتصال وأعد المحاولة.", noCase: "أنشئ ملفًا أو استأنفه أولًا.",
      qrError: "تعذر إنشاء رمز QR لهذا الملف.", demoError: "تعذر تحميل الوثائق التجريبية.",
      kioskReset: "تمت إعادة ضبط الجلسة لحماية بيانات هذا الكشك.", retryable: "أعد المحاولة.",
      demoModeLiveUnavailable: "تحليل الملفات الشخصية غير متاح في الوضع التجريبي. جرّب الوثائق التجريبية.",
      invalidCase: "رمز الملف غير صالح.", noSource: "المصدر غير مذكور في الدليل.",
      reasonTitle: "للمراجعة", scannedCodeInvalid: "رمز QR لا يحتوي على رمز SAHLA صالح.",
      noOfficerSession: "انتهت جلسة الموظف. سجّل الدخول مجددًا.",
      required: "إلزامي", optional: "اختياري", pendingCheck: "النتيجة غير نهائية", noRequirements: "لا توجد متطلبات مسجلة.",
      nameOnDocument: "الاسم في الوثيقة", documentType: "نوع الوثيقة", unknown: "غير معروف", noExtraction: "لا توجد بيانات مستخرجة.",
      loadingDemo: "جارٍ تحميل الوثائق التجريبية…", noDemoDocuments: "لا توجد وثائق تجريبية.",
      attachDemo: "إضافة الوثيقة", loadingDeadlines: "جارٍ تحميل المواعيد…", source: "المصدر",
      loginSuccess: "تم تسجيل الدخول.", openSource: "عرض المصدر",
      analysisInProgress: "انتظر حتى يكتمل التحليل قبل مسح الملف.",
      confirmClearCase: "هل تريد حذف الملف وملفاته من هذا الجهاز ومن الخادم؟",
      requiredNotFinal: "في انتظار التحقق"
    }
  };

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const t = (key) => languageText[sahla.getLanguage() === "fr" ? "fr" : "ar"][key] || key;
  const localize = sahla.localize;
  const currentLanguage = () => sahla.getLanguage();
  const caseKey = "sahla_case";
  const officerKey = "sahla_officer_token";
  let procedures = [];
  let activeCase = null;
  let activeProcedure = null;
  let officerView = null;
  let officerCaseCode = "";
  let selectedFiles = [];
  let uploadPreviewUrls = new Map();
  let localDocumentStates = new Map();
  let analysisQueue = [];
  let analysisRunning = 0;
  let signatureDrawing = false;
  let signatureHasInk = false;
  let cameraStream = null;
  let kioskTimer = null;
  let missingPreviewReady = false;
  let lastMessage = new Map();

  function setFlowText() {
    $$("[data-flow-i18n]").forEach((node) => { node.textContent = t(node.dataset.flowI18n); });
    for (const [id, key] of [["citizen-message", "citizen"], ["officer-message", "officer"]]) {
      const saved = lastMessage.get(id);
      if (saved && saved.key) showMessage(id, t(saved.key), saved.kind);
    }
    if (procedures.length) fillCaseProcedures();
    if (activeCase) renderCitizenCase();
    if (officerView) renderOfficerCase();
  }

  function showMessage(id, message, kind = "info", key = null) {
    const node = document.getElementById(id);
    if (!node) return;
    node.textContent = message;
    node.className = "flow-message" + (kind === "error" ? " error" : kind === "success" ? " success" : "");
    node.hidden = false;
    lastMessage.set(id, { message, key, kind });
  }

  function clearMessage(id) {
    const node = document.getElementById(id);
    if (node) {
      node.hidden = true;
      node.textContent = "";
    }
    lastMessage.delete(id);
  }

  function safeText(value, fallback = "") {
    return typeof value === "string" && value.trim() ? value : fallback;
  }

  function safeHttpUrl(value) {
    try {
      const url = new URL(value);
      return url.protocol === "https:" || url.protocol === "http:" ? url.href : null;
    } catch (_) {
      return null;
    }
  }

  function newNode(tag, className, content) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (content !== undefined && content !== null) node.textContent = content;
    return node;
  }

  function savedCase() {
    try {
      const value = JSON.parse(localStorage.getItem(caseKey) || "null");
      return value && typeof value.case_code === "string" && typeof value.case_token === "string" ? value : null;
    } catch (error) {
      throw new Error(t("networkError"));
    }
  }

  function ensureCase() {
    const value = savedCase();
    if (!value || !activeCase) {
      throw new Error(t("noCase"));
    }
    return value;
  }

  function fillCaseProcedures() {
    const select = $("#case-procedure");
    const previous = select.value;
    select.replaceChildren();
    const placeholder = newNode("option", "", t("chooseProcedure"));
    placeholder.value = "";
    placeholder.disabled = true;
    placeholder.selected = true;
    select.append(placeholder);
    procedures.forEach((procedure) => {
      const option = newNode("option", "", localize(procedure.title) || procedure.id);
      option.value = procedure.id;
      if (procedure.data_status === "to_verify") option.textContent += " — " + t("toVerify");
      select.append(option);
    });
    if (procedures.some((item) => item.id === previous)) select.value = previous;
  }

  function statusLabel(status) {
    const labels = {
      draft: "statusDraft", complete: "statusComplete", sent_back: "statusSentBack", validated: "statusValidated",
      uploaded: "uploading", analyzing: "analyzing", done: "done", failed: "failed", rejected: "rejected"
    };
    return t(labels[status] || status || "awaitingAnalysis");
  }

  function statusClass(result) {
    if (result === "ok" || result === "complete" || result === "done") return "positive";
    if (result === "missing" || result === "expired" || result === "too_old" || result === "unreadable" || result === "failed" || result === "rejected") return "negative";
    if (result === "needs_human_check" || result === "to_verify" || result === "analyzing" || result === "uploaded") return "warning";
    return "";
  }

  const verdictLabels = {
    ok: ["✓", "resultOk"], missing: ["!", "resultMissing"], expired: ["◷", "resultExpired"],
    too_old: ["⌛", "resultTooOld"], unreadable: ["▧", "resultUnreadable"],
    needs_human_check: ["⚠", "resultHuman"]
  };

  function renderChecklist() {
    const list = $("#requirement-checklist");
    list.replaceChildren();
    const items = activeProcedure && Array.isArray(activeProcedure.requirements) ? activeProcedure.requirements : [];
    const verdict = activeCase && activeCase.verdict;
    const finalized = verdict && verdict.pending_documents === 0;
    const byId = new Map(finalized ? verdict.items.map((item) => [item.requirement_id, item]) : []);
    items.forEach((requirement) => {
      const row = newNode("article", "checklist-item");
      const left = newNode("div");
      const label = newNode("div", "checklist-label", localize(requirement.label) || requirement.document_type);
      const detail = newNode("div", "checklist-detail", requirement.required ? t("required") : t("optional"));
      left.append(label, detail);
      const meta = newNode("div", "checklist-meta");
      if (requirement.status === "to_verify") {
        meta.append(newNode("span", "status-tag warning", "⚠ " + t("toVerify")));
      }
      const verdictItem = byId.get(requirement.id);
      if (verdictItem) {
        const definition = verdictLabels[verdictItem.result] || ["•", "awaitingAnalysis"];
        meta.append(newNode("span", "status-tag " + statusClass(verdictItem.result), definition[0] + " " + t(definition[1])));
      } else {
        meta.append(newNode("span", "status-tag", finalized ? t("awaitingAnalysis") : t("pendingCheck")));
      }
      row.append(left, meta);
      list.append(row);
    });
    if (!items.length) list.append(newNode("p", "muted", t("noRequirements")));
    const bring = $("#bring-in-person");
    const inPerson = activeProcedure && Array.isArray(activeProcedure.bring_in_person) ? activeProcedure.bring_in_person : [];
    bring.replaceChildren();
    if (inPerson.length) {
      const heading = newNode("strong", "", t("bringInPerson") + ": ");
      bring.append(heading, document.createTextNode(inPerson.map(localize).filter(Boolean).join(" · ")));
      bring.hidden = false;
    } else {
      bring.hidden = true;
    }
  }

  function fileNames(documentItem) {
    return Array.isArray(documentItem.files) ? documentItem.files.map((file) => file.filename) : [];
  }

  function renderDocuments() {
    const list = $("#document-list");
    list.replaceChildren();
    if (!activeCase.documents.length) list.append(newNode("p", "muted", t("emptyDocs")));
    activeCase.documents.forEach((documentItem) => {
      const status = localDocumentStates.get(documentItem.id) || documentItem.status;
      const card = newNode("article", "document-card");
      const main = newNode("div", "document-card-main");
      const previews = newNode("div", "document-thumbnails");
      const urls = uploadPreviewUrls.get(documentItem.id) || [];
      urls.slice(0, 2).forEach((url) => {
        const image = document.createElement("img");
        image.src = url;
        image.alt = "";
        previews.append(image);
      });
      if (urls.length) main.append(previews);
      const info = newNode("div");
      info.append(newNode("div", "document-name", fileNames(documentItem).join(", ") || documentItem.demo_document_id || documentItem.id));
      info.append(newNode("div", "document-detail", t(status === "uploaded" ? "awaitingAnalysis" : status)));
      if (status === "uploading" || status === "analyzing") {
        const track = newNode("div", "progress-track");
        const fill = newNode("div", "progress-fill");
        fill.style.width = status === "uploading" ? "45%" : "72%";
        track.append(fill);
        info.append(track);
      }
      const localError = localDocumentStates.get(documentItem.id + ":error");
      if (localError) info.append(newNode("div", "document-detail", localError));
      if (documentItem.extraction) info.append(renderExtraction(documentItem.extraction));
      main.append(info);
      card.append(main);
      const actionGroup = newNode("div", "document-actions");
      const state = newNode("span", "state-tag " + statusClass(status), statusLabel(status));
      actionGroup.append(state);
      if (status === "failed") {
        const retry = newNode("button", "button button-secondary button-small", t("retry"));
        retry.type = "button";
        retry.addEventListener("click", () => enqueueAnalysis(documentItem.id));
        actionGroup.append(retry);
      }
      if (status !== "uploading" && status !== "analyzing") {
        // Replace a document (e.g. an expired ID card): remove it, then add the new one. The verdict is recomputed.
        const remove = newNode("button", "button button-secondary button-small", t("removeDocument"));
        remove.type = "button";
        remove.addEventListener("click", async () => {
          remove.disabled = true;
          try {
            const record = ensureCase();
            await sahla.request(
              "/cases/" + encodeURIComponent(record.case_code) + "/documents/" + encodeURIComponent(documentItem.id),
              { method: "DELETE" }
            );
            localDocumentStates.delete(documentItem.id);
            await refreshCitizenCase();
          } catch (error) {
            remove.disabled = false;
            showMessage("citizen-message", error.message || t("networkError"), "error");
          }
        });
        actionGroup.append(remove);
      }
      card.append(actionGroup);
      list.append(card);
    });
  }

  function renderExtraction(extraction) {
    const fields = newNode("div", "extracted-fields");
    const values = Array.isArray(extraction.fields) ? extraction.fields : [];
    values.forEach((field) => {
      const entry = newNode("div", "extracted-field");
      entry.append(newNode("strong", "", field.key + ": "), document.createTextNode(field.value));
      fields.append(entry);
    });
    [
      ["name_on_document_raw", t("nameOnDocument")],
      ["issue_date_raw", t("issueDate")],
      ["expiry_date_raw", t("expiryDate")],
      ["issuing_authority", t("authority")]
    ].forEach(([key, label]) => {
      if (extraction[key]) {
        const entry = newNode("div", "extracted-field");
        entry.append(newNode("strong", "", label + ": "), document.createTextNode(extraction[key]));
        fields.append(entry);
      }
    });
    const readable = newNode("div", "extracted-field");
    readable.append(newNode("strong", "", t("readable") + ": "), document.createTextNode(extraction.readable ? t("yes") : t("no")));
    fields.append(readable);
    return fields;
  }

  function renderVerdict() {
    const summary = $("#verdict-summary");
    const list = $("#verdict-items");
    const qrPanel = $("#qr-panel");
    list.replaceChildren();
    qrPanel.hidden = true;
    const verdict = activeCase.verdict;
    if (!verdict) {
      summary.textContent = t("verdictEmpty");
      return;
    }
    if (verdict.pending_documents > 0) {
      summary.textContent = t("pendingDocs").replace("{count}", String(verdict.pending_documents));
      return;
    }
    summary.textContent = "";
    const banner = newNode("div", "final-verdict" + (verdict.complete ? "" : " incomplete"), t(verdict.complete ? "finalComplete" : "finalIncomplete"));
    list.append(banner);
    verdict.items.forEach((item) => {
      const row = newNode("article", "verdict-item");
      const definition = verdictLabels[item.result] || ["•", "awaitingAnalysis"];
      const icon = newNode("span", "state-tag " + statusClass(item.result), definition[0] + " " + t(definition[1]));
      const content = newNode("div", "verdict-message");
      const requirement = activeProcedure && (activeProcedure.requirements || []).find((entry) => entry.id === item.requirement_id);
      if (requirement) content.append(newNode("strong", "verdict-requirement", localize(requirement.label) || requirement.document_type), document.createElement("br"));
      content.append(document.createTextNode(localize(item.message) || t(definition[1])));
      row.append(icon, content);
      list.append(row);
    });
    if (verdict.can_issue_qr) {
      qrPanel.hidden = false;
      $("#qr-case-code").textContent = activeCase.case_code;
      $("#qr-canvas").hidden = true;
      $("#issue-qr").hidden = false;
    }
  }

  function renderCitizenMissing() {
    const panel = $("#officer-missing-list");
    panel.replaceChildren();
    const missing = activeCase.missing_list;
    if (!missing || activeCase.status !== "sent_back") {
      panel.hidden = true;
      return;
    }
    panel.hidden = false;
    panel.append(newNode("h4", "", t("missingList")));
    const list = document.createElement("ul");
    (missing.items || []).forEach((item) => list.append(newNode("li", "", localize(item.label) || t("askCounter"))));
    panel.append(list);
    if (missing.note) {
      panel.append(newNode("p", "", t("note") + ": " + (localize(missing.note) || "")));
      if (currentLanguage() !== "fr" && missing.note.fr) {
        panel.append(newNode("p", "muted", t("originalFrench") + ": " + missing.note.fr));
      }
    }
  }

  function renderCitizenCase() {
    if (!activeCase) return;
    $("#case-form").hidden = true;
    $("#case-workspace").hidden = false;
    $("#resume-case").hidden = false;
    $("#case-code-display").textContent = activeCase.case_code;
    $("#case-name-display").textContent = activeCase.citizen_name_latin || "";
    $("#case-status-display").textContent = statusLabel(activeCase.status);
    renderChecklist();
    renderDocuments();
    renderVerdict();
    renderCitizenMissing();
  }

  async function loadProcedure(procedureId) {
    activeProcedure = await sahla.request("/procedures/" + encodeURIComponent(procedureId));
    renderChecklist();
  }

  async function refreshCitizenCase() {
    const record = ensureCase();
    const [caseResponse, procedureResponse] = await Promise.all([
      sahla.request("/cases/" + encodeURIComponent(record.case_code)),
      activeProcedure && activeProcedure.id === activeCase.procedure_id
        ? Promise.resolve(activeProcedure)
        : sahla.request("/procedures/" + encodeURIComponent(activeCase.procedure_id))
    ]);
    activeCase = caseResponse;
    activeProcedure = procedureResponse;
    renderCitizenCase();
  }

  async function resumeCitizenCase() {
    let record;
    try { record = savedCase(); } catch (error) {
      showMessage("citizen-message", error.message, "error");
      return;
    }
    if (!record) {
      $("#resume-case").hidden = true;
      return;
    }
    $("#resume-case").hidden = false;
    try {
      activeCase = await sahla.request("/cases/" + encodeURIComponent(record.case_code));
      await loadProcedure(activeCase.procedure_id);
      renderCitizenCase();
    } catch (error) {
      showMessage("citizen-message", error.message, "error");
    }
  }

  $("#case-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    clearMessage("citizen-message");
    const formData = new FormData(event.currentTarget);
    const submit = event.currentTarget.querySelector('button[type="submit"]');
    submit.disabled = true;
    submit.textContent = t("creatingCase");
    try {
      const response = await sahla.request("/cases", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          procedure_id: formData.get("procedure_id"),
          citizen_name_latin: formData.get("citizen_name_latin"),
          citizen_name_arabic: formData.get("citizen_name_arabic") || null,
          language: currentLanguage()
        })
      });
      if (!response.case_code || !response.case_token) throw new Error(t("networkError"));
      localStorage.setItem(caseKey, JSON.stringify({ case_code: response.case_code, case_token: response.case_token }));
      activeCase = response;
      await loadProcedure(activeCase.procedure_id);
      await refreshCitizenCase();
      $("#case-workspace").scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (error) {
      showMessage("citizen-message", error.message || t("networkError"), "error");
    } finally {
      submit.disabled = false;
      submit.textContent = t("createCase");
    }
  });

  $("#resume-case").addEventListener("click", resumeCitizenCase);
  $("#refresh-case").addEventListener("click", async () => {
    try { await refreshCitizenCase(); clearMessage("citizen-message"); }
    catch (error) { showMessage("citizen-message", error.message, "error"); }
  });

  $("#clear-case").addEventListener("click", async () => {
    if (analysisRunning || analysisQueue.length) {
      showMessage("citizen-message", t("analysisInProgress"), "error");
      return;
    }
    if (!window.confirm(t("confirmClearCase"))) return;
    try {
      const record = ensureCase();
      await sahla.request("/cases/" + encodeURIComponent(record.case_code), { method: "DELETE" });
      localStorage.removeItem(caseKey);
      activeCase = null;
      activeProcedure = null;
      localDocumentStates.clear();
      uploadPreviewUrls.forEach((urls) => urls.forEach((url) => URL.revokeObjectURL(url)));
      uploadPreviewUrls.clear();
      $("#case-form").hidden = false;
      $("#case-workspace").hidden = true;
      $("#resume-case").hidden = true;
      clearMessage("citizen-message");
      $("#case-form").scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (error) {
      showMessage("citizen-message", error.message || t("networkError"), "error");
    }
  });

  function validateFiles(files) {
    if (!files.length || files.length > 10) throw new Error(t("fileCountError"));
    const validTypes = new Set(["image/jpeg", "image/png", "image/webp", "application/pdf"]);
    for (const file of files) {
      if (!validTypes.has(file.type)) throw new Error(t("fileTypeError"));
      if (file.size > 10 * 1024 * 1024) throw new Error(t("fileSizeError"));
    }
  }

  async function compressImage(file) {
    if (!file.type.startsWith("image/")) return file;
    let bitmap;
    try {
      bitmap = await createImageBitmap(file);
      const scale = Math.min(1, 2000 / Math.max(bitmap.width, bitmap.height));
      const canvas = document.createElement("canvas");
      canvas.width = Math.max(1, Math.round(bitmap.width * scale));
      canvas.height = Math.max(1, Math.round(bitmap.height * scale));
      const context = canvas.getContext("2d");
      if (!context) throw new Error(t("imageCompressionError"));
      context.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
      const blob = await new Promise((resolve, reject) => {
        canvas.toBlob((result) => result ? resolve(result) : reject(new Error(t("imageCompressionError"))), "image/jpeg", 0.85);
      });
      const filename = file.name.replace(/\.[^.]+$/, "") + ".jpg";
      return new File([blob], filename, { type: "image/jpeg", lastModified: file.lastModified });
    } catch (error) {
      throw new Error(t("imageCompressionError"));
    } finally {
      if (bitmap) bitmap.close();
    }
  }

  function renderSelectedFiles() {
    const list = $("#selected-files");
    list.replaceChildren();
    selectedFiles.forEach((file) => list.append(newNode("span", "file-chip", "▧ " + file.name)));
    if (selectedFiles.length) list.append(newNode("span", "file-chip", selectedFiles.length + " " + t("selectingFiles")));
    $("#upload-submit").disabled = selectedFiles.length === 0;
  }

  $("#document-files").addEventListener("change", (event) => {
    selectedFiles = Array.from(event.target.files || []);
    renderSelectedFiles();
    clearMessage("citizen-message");
  });

  function uploadWithProgress(files, onProgress) {
    const record = ensureCase();
    const form = new FormData();
    files.forEach((file) => form.append("files", file, file.name));
    return new Promise((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      xhr.open("POST", sahla.apiBase + "/cases/" + encodeURIComponent(record.case_code) + "/documents");
      xhr.setRequestHeader("X-Case-Token", record.case_token);
      xhr.upload.addEventListener("progress", (event) => {
        if (event.lengthComputable) onProgress(Math.round((event.loaded / event.total) * 100));
      });
      xhr.addEventListener("load", () => {
        let body = null;
        try { body = JSON.parse(xhr.responseText); } catch (_) { body = null; }
        if (xhr.status >= 200 && xhr.status < 300 && body) resolve(body);
        else {
          const errorMessage = body && body.error ? localize(body.error.message) : "";
          reject(new Error(errorMessage || t("uploadError")));
        }
      });
      xhr.addEventListener("error", () => reject(new Error(t("uploadError"))));
      xhr.addEventListener("timeout", () => reject(new Error(t("uploadError"))));
      xhr.timeout = 60000;
      xhr.send(form);
    });
  }

  $("#upload-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    clearMessage("citizen-message");
    try {
      ensureCase();
      validateFiles(selectedFiles);
      if (activeCase.documents.length >= 15) throw new Error(t("tooManyDocs"));
    } catch (error) {
      showMessage("citizen-message", error.message, "error");
      return;
    }
    const button = $("#upload-submit");
    button.disabled = true;
    const original = t("upload");
    try {
      const compressed = [];
      for (const file of selectedFiles) compressed.push(await compressImage(file));
      button.textContent = t("uploading") + "…";
      const documentItem = await uploadWithProgress(compressed, (progress) => {
        button.textContent = t("uploading") + " " + progress + "%";
      });
      const previews = compressed.filter((file) => file.type.startsWith("image/")).map((file) => URL.createObjectURL(file));
      uploadPreviewUrls.set(documentItem.id, previews);
      localDocumentStates.set(documentItem.id, documentItem.status);
      activeCase.documents.push(documentItem);
      selectedFiles = [];
      $("#document-files").value = "";
      renderSelectedFiles();
      renderDocuments();
      enqueueAnalysis(documentItem.id);
    } catch (error) {
      showMessage("citizen-message", error.message || t("uploadError"), "error");
      button.disabled = false;
    } finally {
      button.textContent = original;
      button.disabled = selectedFiles.length === 0;
    }
  });

  async function refreshAfterAnalysis() {
    try {
      await refreshCitizenCase();
    } catch (error) {
      showMessage("citizen-message", error.message, "error");
    }
  }

  function enqueueAnalysis(documentId) {
    if (!activeCase || localDocumentStates.get(documentId) === "analyzing") return;
    const item = activeCase.documents.find((documentItem) => documentItem.id === documentId);
    if (!item) return;
    const status = localDocumentStates.get(documentId) || item.status;
    if (status === "done" || status === "rejected" || (status === "failed" && item.status !== "failed" && !localDocumentStates.get(documentId + ":error"))) return;
    if (analysisQueue.some((job) => job.documentId === documentId)) return;
    analysisQueue.push({ documentId });
    pumpAnalysisQueue();
  }

  function pumpAnalysisQueue() {
    while (analysisRunning < 3 && analysisQueue.length) {
      const job = analysisQueue.shift();
      analysisRunning++;
      runAnalysis(job.documentId).finally(() => {
        analysisRunning--;
        pumpAnalysisQueue();
      });
    }
  }

  async function runAnalysis(documentId) {
    const caseRecord = savedCase();
    if (!caseRecord) return;
    localDocumentStates.set(documentId, "analyzing");
    localDocumentStates.delete(documentId + ":error");
    renderDocuments();
    try {
      const result = await sahla.request(
        "/cases/" + encodeURIComponent(caseRecord.case_code) + "/documents/" + encodeURIComponent(documentId) + "/analyze",
        { method: "POST" }
      );
      localDocumentStates.set(documentId, result.status);
      if (result.status === "failed" && result.error) localDocumentStates.set(documentId + ":error", localize(result.error.message));
    } catch (error) {
      localDocumentStates.set(documentId, "failed");
      localDocumentStates.set(documentId + ":error", error.message || t("networkError"));
      if (error.body && error.body.error && error.body.error.code === "demo_mode_live_unavailable") {
        showMessage("citizen-message", t("demoModeLiveUnavailable"), "error");
      }
    } finally {
      await refreshAfterAnalysis();
      renderDocuments();
    }
  }

  $("#show-demo-documents").addEventListener("click", async () => {
    const list = $("#demo-document-list");
    list.hidden = false;
    list.replaceChildren(newNode("p", "muted", t("loadingDemo")));
    try {
      const demoDocuments = await sahla.request("/demo/documents");
      list.replaceChildren();
      if (!demoDocuments.length) list.append(newNode("p", "muted", t("noDemoDocuments")));
      demoDocuments.forEach((demoDocument) => {
        const card = newNode("article", "demo-document-card");
        const copy = newNode("div");
        copy.append(newNode("strong", "", localize(demoDocument.label) || demoDocument.id));
        copy.append(newNode("div", "document-detail", "SPECIMEN — DEMO"));
        const attach = newNode("button", "button button-secondary button-small", t("attachDemo"));
        attach.type = "button";
        attach.addEventListener("click", async () => {
          attach.disabled = true;
          try {
            if (activeCase.documents.length >= 15) throw new Error(t("tooManyDocs"));
            const record = ensureCase();
            const documentItem = await sahla.request(
              "/cases/" + encodeURIComponent(record.case_code) + "/documents/demo",
              { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ demo_document_id: demoDocument.id }) }
            );
            activeCase.documents.push(documentItem);
            localDocumentStates.set(documentItem.id, documentItem.status);
            renderDocuments();
            enqueueAnalysis(documentItem.id);
            card.remove();
          } catch (error) {
            attach.disabled = false;
            showMessage("citizen-message", error.message || t("demoError"), "error");
          }
        });
        card.append(copy, attach);
        list.append(card);
      });
    } catch (error) {
      list.replaceChildren(newNode("p", "flow-message error", error.message || t("demoError")));
    }
  });

  function makeQrMatrix(value) {
    const alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:";
    if (value.length > 25 || Array.from(value).some((char) => !alphabet.includes(char))) throw new Error(t("qrError"));
    const bits = [];
    const appendBits = (number, count) => {
      for (let i = count - 1; i >= 0; i--) bits.push((number >>> i) & 1);
    };
    appendBits(0b0010, 4);
    appendBits(value.length, 9);
    for (let i = 0; i < value.length; i += 2) {
      const first = alphabet.indexOf(value[i]);
      if (i + 1 < value.length) appendBits(first * 45 + alphabet.indexOf(value[i + 1]), 11);
      else appendBits(first, 6);
    }
    const dataCapacity = 19 * 8;
    for (let i = 0; i < Math.min(4, dataCapacity - bits.length); i++) bits.push(0);
    while (bits.length % 8) bits.push(0);
    const data = [];
    for (let i = 0; i < bits.length; i += 8) {
      let byte = 0;
      for (let j = 0; j < 8; j++) byte = (byte << 1) | bits[i + j];
      data.push(byte);
    }
    for (let pad = 0; data.length < 19; pad++) data.push(pad % 2 === 0 ? 0xec : 0x11);

    const multiply = (left, right) => {
      let result = 0;
      while (right) {
        if (right & 1) result ^= left;
        left <<= 1;
        if (left & 0x100) left ^= 0x11d;
        right >>>= 1;
      }
      return result;
    };
    const generator = [1];
    for (let i = 0; i < 7; i++) {
      const next = new Array(generator.length + 1).fill(0);
      generator.forEach((coefficient, index) => {
        next[index] ^= coefficient;
        next[index + 1] ^= multiply(coefficient, 1 << i);
      });
      generator.splice(0, generator.length, ...next);
    }
    const remainder = data.concat(new Array(7).fill(0));
    for (let i = 0; i < data.length; i++) {
      const factor = remainder[i];
      for (let j = 0; j < generator.length; j++) remainder[i + j] ^= multiply(generator[j], factor);
    }
    const codewords = data.concat(remainder.slice(data.length));
    const matrix = Array.from({ length: 21 }, () => new Array(21).fill(false));
    const reserved = Array.from({ length: 21 }, () => new Array(21).fill(false));
    const setFunction = (x, y, dark) => {
      if (x >= 0 && x < 21 && y >= 0 && y < 21) {
        matrix[y][x] = dark;
        reserved[y][x] = true;
      }
    };
    const finder = (centerX, centerY) => {
      for (let dy = -1; dy <= 7; dy++) {
        for (let dx = -1; dx <= 7; dx++) {
          const x = centerX + dx;
          const y = centerY + dy;
          const inFinder = dx >= 0 && dx <= 6 && dy >= 0 && dy <= 6;
          const dark = inFinder && (dx === 0 || dx === 6 || dy === 0 || dy === 6 || (dx >= 2 && dx <= 4 && dy >= 2 && dy <= 4));
          setFunction(x, y, dark);
        }
      }
    };
    finder(0, 0);
    finder(14, 0);
    finder(0, 14);
    for (let i = 8; i < 13; i++) {
      if (!reserved[6][i]) setFunction(i, 6, i % 2 === 0);
      if (!reserved[i][6]) setFunction(6, i, i % 2 === 0);
    }
    const formatData = 0b01000;
    let formatRemainder = formatData << 10;
    for (let bit = 14; bit >= 10; bit--) {
      if ((formatRemainder >>> bit) & 1) formatRemainder ^= 0x537 << (bit - 10);
    }
    const format = ((formatData << 10) | formatRemainder) ^ 0x5412;
    const formatBit = (index) => ((format >>> index) & 1) !== 0;
    for (let i = 0; i <= 5; i++) setFunction(8, i, formatBit(i));
    setFunction(8, 7, formatBit(6));
    setFunction(8, 8, formatBit(7));
    setFunction(7, 8, formatBit(8));
    for (let i = 9; i < 15; i++) setFunction(14 - i, 8, formatBit(i));
    for (let i = 0; i < 8; i++) setFunction(20 - i, 8, formatBit(i));
    for (let i = 8; i < 15; i++) setFunction(8, 21 - 15 + i, formatBit(i));
    setFunction(8, 13, true);

    let dataBit = 0;
    let upward = true;
    for (let right = 20; right >= 1; right -= 2) {
      if (right === 6) right = 5;
      for (let step = 0; step < 21; step++) {
        const y = upward ? 20 - step : step;
        for (let offset = 0; offset < 2; offset++) {
          const x = right - offset;
          if (reserved[y][x]) continue;
          const byte = codewords[dataBit >>> 3] || 0;
          const bit = ((byte >>> (7 - (dataBit & 7))) & 1) !== 0;
          matrix[y][x] = bit !== ((x + y) % 2 === 0);
          dataBit++;
        }
      }
      upward = !upward;
    }
    return matrix;
  }

  function drawQr(payload) {
    const canvas = $("#qr-canvas");
    const matrix = makeQrMatrix(payload);
    const context = canvas.getContext("2d");
    const quiet = 4;
    const modules = matrix.length + quiet * 2;
    const scale = Math.floor(canvas.width / modules);
    const offset = Math.floor((canvas.width - scale * modules) / 2);
    context.fillStyle = "#fff";
    context.fillRect(0, 0, canvas.width, canvas.height);
    context.fillStyle = "#10251e";
    matrix.forEach((row, y) => row.forEach((dark, x) => {
      if (dark) context.fillRect(offset + (x + quiet) * scale, offset + (y + quiet) * scale, scale, scale);
    }));
    canvas.hidden = false;
  }

  $("#issue-qr").addEventListener("click", async () => {
    const button = $("#issue-qr");
    button.disabled = true;
    try {
      const record = ensureCase();
      if (!activeCase.verdict || activeCase.verdict.pending_documents !== 0 || !activeCase.verdict.can_issue_qr) {
        throw new Error(t("qrError"));
      }
      const response = await sahla.request("/cases/" + encodeURIComponent(record.case_code) + "/qr", { method: "POST" });
      if (response.case_code !== activeCase.case_code || !response.payload) throw new Error(t("qrError"));
      drawQr(response.payload);
      button.hidden = true;
      $("#qr-canvas").setAttribute("aria-label", t("dossierReady") + " " + response.case_code);
    } catch (error) {
      showMessage("citizen-message", error.message || t("qrError"), "error");
    } finally {
      button.disabled = false;
    }
  });

  $("#read-verdict").addEventListener("click", () => readAloud($("#verdict-title").textContent + ". " + $("#verdict-summary").textContent + ". " + $("#verdict-items").innerText));

  async function readAloud(value) {
    const content = safeText(value).trim().slice(0, 1500);
    if (!content) return;
    try {
      const response = await sahla.request("/tts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: content, language: currentLanguage() })
      });
      if (response && response.audio_url) {
        const audioUrl = new URL(sahla.apiBase + response.audio_url);
        if (audioUrl.origin === new URL(sahla.apiBase).origin) {
          const audio = new Audio(audioUrl.href);
          await audio.play();
          return;
        }
      }
    } catch (_) {
      // The browser voice remains available when server-side speech is unavailable.
    }
    if ("speechSynthesis" in window) {
      const utterance = new SpeechSynthesisUtterance(content);
      utterance.lang = currentLanguage() === "fr" ? "fr-FR" : "ar-DZ";
      window.speechSynthesis.cancel();
      window.speechSynthesis.speak(utterance);
    }
  }

  $("#global-read").addEventListener("click", () => {
    const visible = [$("#case-workspace"), $("#officer-workspace")].find((node) => node && !node.hidden);
    const content = visible ? visible.innerText : document.querySelector("main").innerText;
    readAloud(content);
  });

  $("#load-deadlines").addEventListener("click", async () => {
    const list = $("#deadline-list");
    list.replaceChildren(newNode("p", "muted", t("loadingDeadlines")));
    try {
      const deadlines = await sahla.request("/deadlines");
      list.replaceChildren();
      if (!deadlines.length) list.append(newNode("p", "muted", t("noDeadlines")));
      deadlines.forEach((deadline) => {
        const card = newNode("article", "deadline-card");
        const main = newNode("div", "deadline-main");
        main.append(newNode("strong", "", localize(deadline.title) || deadline.id));
        main.append(newNode("div", "document-detail", deadline.agency + " · " + deadline.due_date));
        if (deadline.status === "to_verify") main.append(newNode("div", "requirement-status", t("toVerify")));
        if (deadline.source && deadline.source.title) {
          const source = newNode("div", "source-detail", deadline.source.title);
          const sourceUrl = safeHttpUrl(deadline.source.url);
          if (sourceUrl) {
            const link = document.createElement("a");
            link.href = sourceUrl;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.textContent = " · " + t("source");
            source.append(link);
          }
          main.append(source);
        }
        const download = newNode("button", "button button-secondary button-small", t("downloadCalendar"));
        download.type = "button";
        download.addEventListener("click", () => downloadCalendar(deadline.id));
        card.append(main, download);
        list.append(card);
      });
    } catch (error) {
      list.replaceChildren(newNode("p", "flow-message error", error.message || t("networkError")));
    }
  });

  async function downloadCalendar(deadlineId) {
    try {
      const path = "/deadlines/" + encodeURIComponent(deadlineId) + "/ics?lang=" + encodeURIComponent(currentLanguage());
      const response = await fetch(sahla.apiBase + path);
      if (!response.ok) throw new Error(t("networkError"));
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = "sahla-deadline-" + deadlineId + ".ics";
      anchor.click();
      URL.revokeObjectURL(url);
    } catch (error) {
      showMessage("citizen-message", error.message || t("networkError"), "error");
    }
  }

  const signatureCanvas = $("#signature-canvas");
  const signatureContext = signatureCanvas.getContext("2d");
  signatureContext.strokeStyle = "#17352f";
  signatureContext.lineWidth = 4;
  signatureContext.lineCap = "round";
  signatureContext.lineJoin = "round";
  signatureCanvas.addEventListener("pointerdown", (event) => {
    signatureDrawing = true;
    signatureHasInk = true;
    signatureCanvas.setPointerCapture(event.pointerId);
    const rect = signatureCanvas.getBoundingClientRect();
    signatureContext.beginPath();
    signatureContext.moveTo((event.clientX - rect.left) * signatureCanvas.width / rect.width, (event.clientY - rect.top) * signatureCanvas.height / rect.height);
    signatureCanvas.classList.add("is-drawing");
  });
  signatureCanvas.addEventListener("pointermove", (event) => {
    if (!signatureDrawing) return;
    const rect = signatureCanvas.getBoundingClientRect();
    signatureContext.lineTo((event.clientX - rect.left) * signatureCanvas.width / rect.width, (event.clientY - rect.top) * signatureCanvas.height / rect.height);
    signatureContext.stroke();
  });
  const stopSignature = () => { signatureDrawing = false; signatureCanvas.classList.remove("is-drawing"); };
  signatureCanvas.addEventListener("pointerup", stopSignature);
  signatureCanvas.addEventListener("pointercancel", stopSignature);
  $("#clear-signature").addEventListener("click", () => {
    signatureContext.clearRect(0, 0, signatureCanvas.width, signatureCanvas.height);
    signatureHasInk = false;
  });
  $("#save-signature").addEventListener("click", async () => {
    if (!signatureHasInk) {
      showMessage("citizen-message", t("signatureEmpty"), "error");
      return;
    }
    try {
      const record = ensureCase();
      const blob = await new Promise((resolve) => signatureCanvas.toBlob(resolve, "image/png"));
      if (!blob) throw new Error(t("networkError"));
      await sahla.request("/cases/" + encodeURIComponent(record.case_code) + "/signature", {
        method: "POST",
        headers: { "Content-Type": "image/png" },
        body: blob
      });
      showMessage("citizen-message", t("signatureSaved"), "success");
    } catch (error) {
      showMessage("citizen-message", error.message || t("networkError"), "error");
    }
  });

  function officerToken() {
    const expiry = Number(sessionStorage.getItem("sahla_officer_expiry") || 0);
    if (!sessionStorage.getItem(officerKey) || (expiry && Date.now() >= expiry)) {
      sessionStorage.removeItem(officerKey);
      sessionStorage.removeItem("sahla_officer_expiry");
      return null;
    }
    return sessionStorage.getItem(officerKey);
  }

  function updateOfficerState() {
    const authenticated = Boolean(officerToken());
    $("#officer-login-form").hidden = authenticated;
    $("#officer-workspace").hidden = !authenticated;
    $("#officer-logout").hidden = !authenticated;
  }

  $("#officer-login-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    clearMessage("officer-message");
    const button = event.currentTarget.querySelector('button[type="submit"]');
    button.disabled = true;
    button.textContent = t("loggingIn");
    try {
      const response = await sahla.request("/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: $("#officer-email").value.trim(), password: $("#officer-password").value })
      });
      if (!response.access_token) throw new Error(t("networkError"));
      sessionStorage.setItem(officerKey, response.access_token);
      sessionStorage.setItem("sahla_officer_expiry", String(Date.now() + response.expires_in * 1000));
      updateOfficerState();
      showMessage("officer-message", t("loginSuccess"), "success");
    } catch (error) {
      showMessage("officer-message", error.message || t("networkError"), "error");
    } finally {
      button.disabled = false;
      button.textContent = t("login");
    }
  });

  $("#officer-logout").addEventListener("click", () => {
    sessionStorage.removeItem(officerKey);
    sessionStorage.removeItem("sahla_officer_expiry");
    officerView = null;
    $("#officer-case-view").hidden = true;
    updateOfficerState();
    clearMessage("officer-message");
  });

  function mapReason(reason) {
    const keys = {
      name_mismatch: "nameMismatch", date_unparseable: "dateUnparseable", required_field_missing: "fieldMissing",
      low_confidence: "lowConfidence", duplicate_document: "duplicateDocument", requirement_to_verify: "requirementUnverified",
      name_variant: "nameVariant", checked_at_counter: "checkedAtCounter"
    };
    return t(keys[reason] || "reasonTitle");
  }

  function renderOfficerCase() {
    if (!officerView) return;
    const caseItem = officerView.case;
    const procedure = officerView.procedure;
    $("#officer-case-summary").textContent = [
      t("caseLabel") + " " + caseItem.case_code,
      caseItem.citizen_name_latin,
      localize(procedure.title) || procedure.id
    ].filter(Boolean).join(" · ");
    const requirementRoot = $("#officer-requirements");
    requirementRoot.replaceChildren();
    const verdictItems = new Map((caseItem.verdict && caseItem.verdict.items || []).map((item) => [item.requirement_id, item]));
    (procedure.requirements || []).forEach((requirement) => {
      const row = newNode("article", "officer-requirement");
      const verdict = verdictItems.get(requirement.id);
      if (verdict && verdict.result === "needs_human_check") row.classList.add("needs-human");
      row.append(newNode("strong", "", localize(requirement.label) || requirement.document_type));
      if (verdict) {
        const definition = verdictLabels[verdict.result] || ["•", "awaitingAnalysis"];
        row.append(newNode("div", "status-tag " + statusClass(verdict.result), definition[0] + " " + t(definition[1])));
        if (verdict.result === "needs_human_check") {
          const reasons = newNode("ul", "reason-list");
          verdict.reasons.forEach((reason) => reasons.append(newNode("li", "", mapReason(reason))));
          row.append(reasons);
        }
      }
      if (requirement.status === "to_verify") row.append(newNode("div", "requirement-status", t("toVerify")));
      if (requirement.source && requirement.source.title) {
        const source = newNode("div", "source-detail", requirement.source.title + " · " + (requirement.source.consulted_on || ""));
        const sourceUrl = safeHttpUrl(requirement.source.url);
        if (sourceUrl) {
          const anchor = document.createElement("a");
          anchor.href = sourceUrl;
          anchor.target = "_blank";
          anchor.rel = "noopener noreferrer";
          anchor.textContent = " " + t("openSource");
          source.append(anchor);
        }
        row.append(source);
      } else {
        row.append(newNode("div", "source-detail", t("sourceUnavailable")));
      }
      requirementRoot.append(row);
    });

    const documentRoot = $("#officer-documents");
    documentRoot.replaceChildren();
    (caseItem.documents || []).forEach((documentItem) => {
      const card = newNode("article", "officer-requirement");
      card.append(newNode("strong", "", fileNames(documentItem).join(", ") || documentItem.demo_document_id || documentItem.id));
      card.append(newNode("div", "status-tag " + statusClass(documentItem.status), statusLabel(documentItem.status)));
      if (documentItem.extraction) {
        const extraction = documentItem.extraction;
        const fields = renderExtraction(extraction);
        card.append(fields);
        card.append(newNode("div", "source-detail", t("documentType") + ": " + (extraction.document_type || t("unknown"))));
        card.append(newNode("div", "source-detail", t("confidence") + ": " + (extraction.confidence || t("unknown"))));
      } else {
        card.append(newNode("div", "source-detail", t("noExtraction")));
      }
      documentRoot.append(card);
    });
    if (!(caseItem.documents || []).length) documentRoot.append(newNode("p", "muted", t("emptyDocs")));
    $("#officer-case-view").hidden = false;
    renderMissingChoices();
  }

  async function openOfficerCase(code) {
    if (!officerToken()) {
      updateOfficerState();
      throw new Error(t("noOfficerSession"));
    }
    const normalized = code.trim().toUpperCase().replace(/^SAHLA:/, "");
    if (!/^SAH-[A-HJ-NP-Z2-9]{6}$/.test(normalized)) throw new Error(t("invalidCase"));
    officerCaseCode = normalized;
    officerView = await sahla.request("/officer/cases/" + encodeURIComponent(normalized));
    renderOfficerCase();
  }

  $("#officer-lookup-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    clearMessage("officer-message");
    try {
      await openOfficerCase($("#officer-case-code").value);
      $("#officer-case-view").scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (error) {
      showMessage("officer-message", error.message || t("networkError"), "error");
    }
  });

  function stopQrScanner() {
    if (cameraStream) {
      cameraStream.getTracks().forEach((track) => track.stop());
      cameraStream = null;
    }
    $("#qr-video").hidden = true;
  }

  $("#start-scan").addEventListener("click", async () => {
    if (!("BarcodeDetector" in window) || !navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      showMessage("officer-message", t("cameraUnavailable"));
      return;
    }
    try {
      const detector = new BarcodeDetector({ formats: ["qr_code"] });
      cameraStream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" }, audio: false });
      const video = $("#qr-video");
      video.srcObject = cameraStream;
      video.hidden = false;
      await video.play();
      showMessage("officer-message", t("scanning"));
      const scan = async () => {
        if (!cameraStream) return;
        try {
          const results = await detector.detect(video);
          const value = results[0] && results[0].rawValue;
          if (value) {
            stopQrScanner();
            clearMessage("officer-message");
            if (!value.startsWith("SAHLA:")) throw new Error(t("scannedCodeInvalid"));
            $("#officer-case-code").value = value.slice("SAHLA:".length);
            await openOfficerCase($("#officer-case-code").value);
            return;
          }
        } catch (error) {
          stopQrScanner();
          showMessage("officer-message", error.message || t("cameraUnavailable"), "error");
          return;
        }
        if (cameraStream) window.setTimeout(scan, 300);
      };
      scan();
    } catch (_) {
      stopQrScanner();
      showMessage("officer-message", t("cameraUnavailable"), "error");
    }
  });

  function renderMissingChoices() {
    const root = $("#missing-requirements");
    const checked = new Set($$("#missing-requirements input:checked").map((input) => input.value));
    root.replaceChildren();
    (officerView.procedure.requirements || []).forEach((requirement) => {
      const label = newNode("label", "missing-choice");
      const input = document.createElement("input");
      input.type = "checkbox";
      input.value = requirement.id;
      input.checked = checked.has(requirement.id);
      const content = newNode("span", "", localize(requirement.label) || requirement.document_type);
      label.append(input, content);
      root.append(label);
    });
  }

  $("#begin-missing-list").addEventListener("click", () => {
    $("#missing-list-form").hidden = false;
    $("#missing-preview").hidden = true;
    missingPreviewReady = false;
    $("#confirm-missing").disabled = true;
    $("#missing-list-form").scrollIntoView({ behavior: "smooth", block: "center" });
  });

  function getMissingListDraft() {
    const items = $$("#missing-requirements input:checked").map((input) => ({ requirement_id: input.value, free_text_fr: null }));
    const other = $("#missing-free-text").value.trim();
    if (other) items.push({ requirement_id: null, free_text_fr: other });
    return { items, note_fr: $("#missing-note").value.trim() || null };
  }

  $("#missing-list-form").addEventListener("input", () => {
    missingPreviewReady = false;
    $("#confirm-missing").disabled = true;
    $("#missing-preview").hidden = true;
  });

  $("#preview-missing").addEventListener("click", () => {
    const draft = getMissingListDraft();
    if (!draft.items.length) {
      showMessage("officer-message", t("chooseAtLeastOne"), "error");
      return;
    }
    const preview = $("#missing-preview");
    preview.replaceChildren(newNode("h4", "", t("missingPreviewTitle")));
    const list = document.createElement("ul");
    draft.items.forEach((item) => {
      const requirement = officerView.procedure.requirements.find((entry) => entry.id === item.requirement_id);
      list.append(newNode("li", "", requirement ? localize(requirement.label) : item.free_text_fr));
    });
    preview.append(list);
    if (draft.note_fr) preview.append(newNode("p", "", t("note") + ": " + draft.note_fr));
    preview.hidden = false;
    missingPreviewReady = true;
    $("#confirm-missing").disabled = false;
    clearMessage("officer-message");
  });

  $("#missing-list-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!missingPreviewReady) {
      showMessage("officer-message", t("previewRequired"), "error");
      return;
    }
    const draft = getMissingListDraft();
    try {
      await sahla.request("/officer/cases/" + encodeURIComponent(officerCaseCode) + "/missing-list", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(draft)
      });
      showMessage("officer-message", t("missingSent"), "success");
      officerView = await sahla.request("/officer/cases/" + encodeURIComponent(officerCaseCode));
      renderOfficerCase();
      $("#missing-list-form").hidden = true;
      if (activeCase && activeCase.case_code === officerCaseCode) await refreshCitizenCase();
    } catch (error) {
      showMessage("officer-message", error.message || t("networkError"), "error");
    }
  });

  $("#validate-case").addEventListener("click", async () => {
    try {
      await sahla.request("/officer/cases/" + encodeURIComponent(officerCaseCode) + "/validate", { method: "POST" });
      officerView = await sahla.request("/officer/cases/" + encodeURIComponent(officerCaseCode));
      renderOfficerCase();
      showMessage("officer-message", t("validated"), "success");
    } catch (error) {
      showMessage("officer-message", error.message || t("networkError"), "error");
    }
  });

  function resetKioskTimer() {
    if (new URLSearchParams(location.search).get("kiosk") !== "1") return;
    window.clearTimeout(kioskTimer);
    kioskTimer = window.setTimeout(() => {
      localStorage.removeItem(caseKey);
      activeCase = null;
      activeProcedure = null;
      analysisQueue = [];
      localDocumentStates.clear();
      $("#case-form").hidden = false;
      $("#case-workspace").hidden = true;
      $("#resume-case").hidden = true;
      showMessage("citizen-message", t("kioskReset"), "success");
      window.scrollTo({ top: 0, behavior: "smooth" });
    }, 120000);
  }

  if (new URLSearchParams(location.search).get("kiosk") === "1") {
    document.body.classList.add("kiosk-mode");
    ["pointerdown", "keydown", "touchstart", "mousemove"].forEach((eventName) => {
      document.addEventListener(eventName, resetKioskTimer, { passive: true });
    });
    resetKioskTimer();
  }

  window.addEventListener("sahla:procedures", (event) => {
    procedures = event.detail;
    fillCaseProcedures();
  });
  window.addEventListener("sahla:language", setFlowText);
  setFlowText();
  updateOfficerState();
  resumeCitizenCase();
})();
