/* ============================================================
   SAHLA — app.js
   Core runtime shared by every page:
   - light/dark theme (persisted, follows OS by default)
   - language switch FR / AR / Darija (persisted across pages)
   - health banner, procedure catalogue, assistant (Q&A)
   - navigation, scroll reveals, animated wave background
   Exposes window.SAHLA for workflows.js.
   ============================================================ */
(() => {
  const apiBase = document.querySelector('meta[name="api-base-url"]').content.replace(/\/+$/, "");
  const supportedLanguages = ["fr", "ar", "darija"];
  const THEME_KEY = "sahla-theme";
  const LANG_KEY = "sahla-lang";
  const MIC_DEVICE_KEY = "sahla-mic-device";
  const MIC_GAIN_KEY = "sahla-mic-gain";

  const translations = {
    fr: {
      secureNote: "Vos démarches, en toute simplicité", retry: "Réessayer", demoBanner: "Mode démo — réponses d’IA préenregistrées", backendUnavailable: "Le service est momentanément indisponible. Vérifiez la connexion au serveur puis réessayez.",
      homeLabel: "SAHLA, accueil", languageGroupLabel: "Choisir la langue", eyebrow: "Assistant des démarches administratives", heroTitle: "Les démarches publiques,", heroAccent: "plus simples.", heroCopy: "Posez vos questions, comprenez les documents nécessaires et préparez votre dossier avec un accompagnement clair, en français, en arabe ou en darija.", askCta: "Poser une question", languageCta: "Choisir ma langue", guideLabel: "VOTRE PARCOURS", guideTitle: "Un dossier, étape par étape", stepOne: "Choisissez une démarche", stepTwo: "Vérifiez les pièces à fournir", stepThree: "Présentez votre dossier au guichet", stepsAria: "Les étapes pour préparer un dossier",
      languageTitle: "Comment souhaitez-vous continuer ?", languageCopy: "Choisissez votre langue. Les réponses et les informations du service s’afficheront dans cette langue quand elles sont disponibles.", frenchHint: "Continuer en français", arabicHint: "متابعة باللغة العربية", darijaHint: "بالدارجة الجزائرية", assistantEyebrow: "Une réponse appuyée sur les sources", assistantTitle: "Une question sur vos démarches ?", assistantCopy: "Posez votre question par écrit ou à la voix. Les réponses s’appuient sur le catalogue des procédures et indiquent les pièces qui restent à vérifier.", privacyNote: "<strong>Vos données restent limitées au nécessaire.</strong> Ne saisissez pas de numéro d’identité ni d’information sensible.",
      procedureLabel: "Démarche (facultatif)", allProcedures: "Toutes les démarches", questionLabel: "Votre question", questionPlaceholder: "Ex. Quels documents dois-je préparer ?", voiceHint: "Votre réponse s’affichera ici.", dictateQuestion: "Dicter ma question", sendQuestion: "Envoyer la question", answerLabel: "Réponse de SAHLA", readAloud: "Écouter", loading: "Recherche d’une réponse…", requiredQuestion: "Écrivez votre question pour continuer.", questionFailed: "Impossible d’obtenir une réponse pour le moment.", askAtCounter: "À vérifier au guichet", citation: "Élément cité", sourceUnavailable: "Source non indiquée dans le catalogue.", toVerify: "À vérifier — information non confirmée", demoLabel: "Réponse préenregistrée (démo)", outOfScope: "Pour cette question, veuillez vous renseigner auprès du guichet.", servicesTitle: "Un accompagnement clair", servicesCopy: "SAHLA vous aide à comprendre les étapes et à préparer les bonnes pièces, sans remplacer la décision de l’administration.", serviceAskTitle: "Posez vos questions", serviceAskCopy: "Obtenez une explication dans la langue de votre choix, avec les références disponibles.", serviceDocsTitle: "Comprenez les pièces", serviceDocsCopy: "Consultez les exigences et repérez les éléments indiqués comme restant à vérifier.", serviceCounterTitle: "Gardez le contact humain", serviceCounterCopy: "Pour une situation particulière, l’agent au guichet reste votre interlocuteur.", footerNote: "Assistant d’information — les exigences sont issues du catalogue de procédures.", voiceUnsupported: "La saisie vocale n’est pas disponible dans ce navigateur.", voiceListening: "Je vous écoute…", voiceError: "La saisie vocale a échoué. Vous pouvez écrire votre question.", voiceDenied: "Microphone refusé. Autorisez le microphone dans votre navigateur, puis réessayez.", voiceNetwork: "Le service de dictée est injoignable. Vous pouvez écrire votre question.", voiceNoSpeech: "Aucune voix détectée. Réessayez.", micRequesting: "Demande d’accès au microphone…", micHelpBlocked: "Le microphone est bloqué. Autorisez-le via l’icône 🎙 de la barre d’adresse (ou des réglages du navigateur), puis réessayez.", micHelpFrame: "Dans cet aperçu, la fenêtre bloque le microphone. Ouvrez la page dans un nouvel onglet pour pouvoir l’autoriser.", micOpenTab: "Ouvrir dans un nouvel onglet", micHelpUnsupported: "Impossible de demander le microphone ici. Essayez un autre navigateur ou ouvrez la page dans un nouvel onglet.", healthRetrying: "Vérification de la connexion…", proceduresUnavailable: "Impossible de charger le catalogue des démarches.",
      navHome: "Accueil", navAssistant: "L’assistant", navDossier: "Créer un dossier", navAgent: "Espace agent", mainNavLabel: "Navigation principale", navMenuLabel: "Ouvrir le menu", themeToDark: "Activer le thème sombre", themeToLight: "Activer le thème clair", skipLink: "Aller au contenu",
      trustTitle: "Pourquoi SAHLA ?", trustCopy: "Un outil d’aide à la préparation, conçu pour être honnête sur ce qu’il sait et sur ce qu’il ne sait pas.",
      trust1Title: "Des réponses sourcées", trust1Copy: "Chaque exigence provient du catalogue des procédures, avec sa source quand elle est disponible.",
      trust2Title: "L’incertitude est visible", trust2Copy: "Les informations non confirmées sont signalées « à vérifier ». SAHLA ne présente rien comme officiellement vérifié.",
      trust3Title: "Vos documents restent les vôtres", trust3Copy: "Vos fichiers servent uniquement à l’analyse de votre dossier. Vous pouvez effacer votre dossier à tout moment.",
      trust4Title: "Trois langues, un seul service", trust4Copy: "Français, arabe et darija : l’interface s’adapte entièrement, y compris en lecture de droite à gauche.",
      ctaTitle: "Prêt à préparer votre dossier ?", ctaCommence: "Commencez en deux minutes : choisissez une démarche, ajoutez vos pièces et suivez l’état de votre dossier. Les agents disposent d’un espace dédié pour vérifier les dossiers.",
      faqTitle: "Questions fréquentes",
      faqQ1: "SAHLA est-il un service officiel ?", faqA1: "SAHLA est un assistant d’information. Il vous aide à comprendre les démarches et à préparer vos pièces, mais la décision appartient toujours à l’administration.",
      faqQ2: "L’intelligence artificielle valide-t-elle mon dossier ?", faqA2: "Non. L’IA explique et extrait les informations ; ce sont des règles de validation précises, exécutées côté serveur, qui déterminent l’état de votre dossier.",
      faqQ3: "Puis-je poser des questions dans ma langue ?", faqA3: "Oui. SAHLA répond en français, en arabe et en darija. L’interface bascule entièrement en lecture de droite à gauche pour l’arabe et la darija.",
      askTipsTitle: "Bien poser sa question", askTip1: "Indiquez la démarche concernée quand c’est possible.", askTip2: "Posez une question à la fois pour une réponse plus précise.", askTip3: "Ne saisissez ni numéro d’identité ni donnée sensible.",
      micSettingsLabel: "Paramètres du microphone", micSettingsTitle: "Paramètres du microphone", micDeviceLabel: "Microphone", micDefaultDevice: "Microphone par défaut", micGainLabel: "Niveau d’entrée", micTest: "Tester le microphone", micTesting: "Test en cours — parlez normalement.", micTestStopped: "Test terminé.", micTestFailed: "Impossible d’accéder à ce microphone.", micLevelLabel: "Niveau du microphone"
    },
    ar: {
      secureNote: "إجراءاتك، ببساطة", retry: "إعادة المحاولة", demoBanner: "وضع تجريبي — إجابات الذكاء الاصطناعي مسجلة مسبقًا", backendUnavailable: "الخدمة غير متاحة مؤقتًا. تحقق من الاتصال بالخادم ثم أعد المحاولة.",
      homeLabel: "سهلة، الصفحة الرئيسية", languageGroupLabel: "اختر اللغة", eyebrow: "مساعد الإجراءات الإدارية", heroTitle: "الإجراءات الإدارية،", heroAccent: "أصبحت أسهل.", heroCopy: "اطرح أسئلتك، وتعرّف على الوثائق المطلوبة، وحضّر ملفك بمساعدة واضحة بالعربية أو الفرنسية أو الدارجة.", askCta: "اطرح سؤالًا", languageCta: "اختر لغتك", guideLabel: "خطواتك", guideTitle: "ملفك، خطوة بخطوة", stepOne: "اختر الإجراء", stepTwo: "تحقق من الوثائق المطلوبة", stepThree: "قدّم ملفك في الشباك", stepsAria: "خطوات تحضير الملف",
      languageTitle: "كيف تريد المتابعة؟", languageCopy: "اختر لغتك. ستظهر الإجابات ومعلومات الخدمة بها عند توفرها.", frenchHint: "المتابعة بالفرنسية", arabicHint: "المتابعة باللغة العربية", darijaHint: "بالدارجة الجزائرية", assistantEyebrow: "إجابة تستند إلى المصادر", assistantTitle: "هل لديك سؤال حول إجراءاتك؟", assistantCopy: "اكتب سؤالك أو أمْلِه صوتيًا. تستند الإجابات إلى دليل الإجراءات وتوضح الوثائق التي تحتاج إلى التحقق.", privacyNote: "<strong>نطلب المعلومات الضرورية فقط.</strong> لا تُدخل رقم الهوية أو أي معلومات حساسة.",
      procedureLabel: "الإجراء (اختياري)", allProcedures: "جميع الإجراءات", questionLabel: "سؤالك", questionPlaceholder: "مثال: ما الوثائق التي يجب تحضيرها؟", voiceHint: "ستظهر الإجابة هنا.", dictateQuestion: "أملِ سؤالك", sendQuestion: "إرسال السؤال", answerLabel: "إجابة سهلة", readAloud: "استمع", loading: "جارٍ البحث عن إجابة…", requiredQuestion: "اكتب سؤالك للمتابعة.", questionFailed: "تعذر الحصول على إجابة الآن.", askAtCounter: "يرجى الاستفسار في الشباك", citation: "المتطلب المذكور", sourceUnavailable: "لم يُذكر المصدر في الدليل.", toVerify: "يحتاج إلى التحقق — المعلومة غير مؤكدة", demoLabel: "إجابة مسجلة مسبقًا (تجريبية)", outOfScope: "يرجى الاستفسار في الشباك بخصوص هذا السؤال.", servicesTitle: "مرافقة واضحة", servicesCopy: "تساعدك سهلة على فهم الخطوات وتحضير الوثائق، دون أن تحل محل قرار الإدارة.", serviceAskTitle: "اطرح أسئلتك", serviceAskCopy: "احصل على شرح بلغتك مع المراجع المتاحة.", serviceDocsTitle: "تعرّف على الوثائق", serviceDocsCopy: "اطّلع على المتطلبات وما يحتاج منها إلى التحقق.", serviceCounterTitle: "الموظف يبقى إلى جانبك", serviceCounterCopy: "في الحالات الخاصة، يمكنك التواصل مع الموظف في الشباك.", footerNote: "مساعد معلومات — المتطلبات مستمدة من دليل الإجراءات.", voiceUnsupported: "الإملاء الصوتي غير متاح في هذا المتصفح.", voiceListening: "نستمع إليك…", voiceError: "تعذر الإملاء الصوتي. يمكنك كتابة سؤالك.", voiceDenied: "تم رفض الميكروفون. اسمح باستخدام الميكروفون في المتصفح ثم أعد المحاولة.", voiceNetwork: "خدمة الإملاء الصوتي غير متاحة. يمكنك كتابة سؤالك.", voiceNoSpeech: "لم يُرصد أي صوت. أعد المحاولة.", micRequesting: "جارٍ طلب إذن الميكروفون…", micHelpBlocked: "الميكروفون محظور. اسمح به عبر أيقونة 🎙 في شريط العنوان (أو من إعدادات المتصفح) ثم أعد المحاولة.", micHelpFrame: "في هذه المعاينة، النافذة تحظر الميكروفون. افتح الصفحة في علامة تبويب جديدة لتمكين السماح به.", micOpenTab: "فتح في علامة تبويب جديدة", micHelpUnsupported: "تعذر طلب الميكروفون هنا. جرّب متصفحًا آخر أو افتح الصفحة في علامة تبويب جديدة.", healthRetrying: "جارٍ التحقق من الاتصال…", proceduresUnavailable: "تعذر تحميل دليل الإجراءات.",
      navHome: "الرئيسية", navAssistant: "المساعد", navDossier: "إنشاء ملف", navAgent: "فضاء الموظف", mainNavLabel: "التنقل الرئيسي", navMenuLabel: "فتح القائمة", themeToDark: "تفعيل الوضع الداكن", themeToLight: "تفعيل الوضع الفاتح", skipLink: "الانتقال إلى المحتوى",
      trustTitle: "لماذا سهلة؟", trustCopy: "أداة لمساعدةك على تحضير ملفاتك، مصممة لتكون صادقة فيما تعرفه وما لا تعرفه.",
      trust1Title: "إجابات مدعومة بالمصادر", trust1Copy: "كل متطلب مأخوذ من دليل الإجراءات، مع ذكر المصدر عند توفره.",
      trust2Title: "عدم اليقين ظاهر", trust2Copy: "المعلومات غير المؤكدة موضحة بـ «يحتاج إلى التحقق». لا تقدّم سهلة أي معلومة كأنها موثقة رسميًا.",
      trust3Title: "وثائقك تبقى لك", trust3Copy: "تُستخدم ملفاتك لتحليل ملفك فقط. يمكنك مسح ملفك في أي وقت.",
      trust4Title: "ثلاث لغات، خدمة واحدة", trust4Copy: "الفرنسية والعربية والدارجة: يتكيّف الواجهة بالكامل، بما في ذلك القراءة من اليمين إلى اليسار.",
      ctaTitle: "جاهز لتحضير ملفك؟", ctaCommence: "ابدأ في دقيقتين: اختر إجراءً، أضف وثائقك وتابع حالة ملفك. يتوفر الموظفون على فضاء مخصص للتحقق من الملفات.",
      faqTitle: "أسئلة شائعة",
      faqQ1: "هل سهلة خدمة رسمية؟", faqA1: "سهلة مساعد معلومات. يساعدك على فهم الإجراءات وتحضير وثائقك، لكن القرار يبقى للإدارة دائمًا.",
      faqQ2: "هل يصادق الذكاء الاصطناعي على ملفي؟", faqA2: "لا. يشرح الذكاء الاصطناعي ويستخرج المعلومات؛ قواعد تحقق محددة تُنفَّذ في الخادم هي التي تحدد حالة ملفك.",
      faqQ3: "هل يمكنني طرح الأسئلة بلغتي؟", faqA3: "نعم. تجيب سهلة بالفرنسية والعربية والدارجة. تتبدّل الواجهة بالكامل إلى القراءة من اليمين إلى اليسار للعربية والدارجة.",
      askTipsTitle: "كيف تطرح سؤالك", askTip1: "حدّد الإجراء المعني إن أمكن.", askTip2: "اطرح سؤالًا واحدًا في كل مرة لحصول على إجابة أدق.", askTip3: "لا تُدخل رقم هوية ولا معلومات حساسة.",
      micSettingsLabel: "إعدادات الميكروفون", micSettingsTitle: "إعدادات الميكروفون", micDeviceLabel: "الميكروفون", micDefaultDevice: "الميكروفون الافتراضي", micGainLabel: "مستوى الإدخال", micTest: "اختبار الميكروفون", micTesting: "جارٍ الاختبار — تكلّم بشكل طبيعي.", micTestStopped: "انتهى الاختبار.", micTestFailed: "تعذر الوصول إلى هذا الميكروفون.", micLevelLabel: "مستوى الميكروفون"
    },
    darija: {
      secureNote: "إجراءاتك، ببساطة", retry: "عاود المحاولة", demoBanner: "وضع تجريبي — إجابات الذكاء الاصطناعي مسجلة مسبقًا", backendUnavailable: "الخدمة ما راهيش متوفرة مؤقتًا. تحقق من الاتصال بالخادم وعاود المحاولة.",
      homeLabel: "سهلة، الصفحة الرئيسية", languageGroupLabel: "اختار اللغة", eyebrow: "مساعد الإجراءات الإدارية", heroTitle: "الإجراءات الإدارية،", heroAccent: "أسهل عليك.", heroCopy: "اسقسي على الإجراءات، اعرف الوثائق اللازمة، وحضّر ملفك بمساعدة واضحة بالعربية ولا بالفرنسية ولا بالدارجة.", askCta: "اسقسي سؤال", languageCta: "اختار لغتك", guideLabel: "المراحل تاعك", guideTitle: "ملفك، مرحلة بمرحلة", stepOne: "اختار الإجراء", stepTwo: "شوف الوثائق اللازمة", stepThree: "دي ملفك للشباك", stepsAria: "مراحل تحضير الملف",
      languageTitle: "كيفاش تحب تكمل؟", languageCopy: "اختار لغتك. الإجابات ومعلومات الخدمة يبانولك بهاد اللغة كي تكون متوفرة.", frenchHint: "كمل بالفرنسية", arabicHint: "كمل بالعربية", darijaHint: "بالدارجة الجزائرية", assistantEyebrow: "إجابة مبنية على المصادر", assistantTitle: "عندك سؤال على الإجراءات؟", assistantCopy: "اكتب سؤالك ولا قولُه بالصوت. الإجابات تعتمد على دليل الإجراءات وتبيّن الوثائق اللي لازم تتأكد منها.", privacyNote: "<strong>نطلبو غير المعلومات الضرورية.</strong> ما تكتبش رقم بطاقة الهوية ولا معلومات حساسة.",
      procedureLabel: "الإجراء (اختياري)", allProcedures: "كامل الإجراءات", questionLabel: "سؤالك", questionPlaceholder: "مثال: واش من وثائق لازم نحضّر؟", voiceHint: "الإجابة تبان هنا.", dictateQuestion: "قول سؤالك بالصوت", sendQuestion: "ابعث السؤال", answerLabel: "إجابة سهلة", readAloud: "اسمع", loading: "نقلبو على إجابة…", requiredQuestion: "اكتب سؤالك باش تكمل.", questionFailed: "ما قدرناش نجيبو إجابة درك.", askAtCounter: "اسقسي في الشباك", citation: "الوثيقة المذكورة", sourceUnavailable: "المصدر ما راهوش مذكور في الدليل.", toVerify: "لازم التأكد — المعلومة مازالت مش مؤكدة", demoLabel: "إجابة مسجلة من قبل (تجريبية)", outOfScope: "على هاد السؤال، اسقسي في الشباك.", servicesTitle: "مرافقة واضحة", servicesCopy: "سهلة تعاونك تفهم المراحل وتحضّر الوثائق، بصح القرار يبقى عند الإدارة.", serviceAskTitle: "اسقسي على واش تحب", serviceAskCopy: "خُذ شرح بلغتك ومعاه المراجع المتوفرة.", serviceDocsTitle: "افهم الوثائق", serviceDocsCopy: "شوف المتطلبات واعرف واش لازم تتأكد منه.", serviceCounterTitle: "الموظف ديما موجود", serviceCounterCopy: "إذا كانت حالتك خاصة، الموظف في الشباك يقدر يعاونك.", footerNote: "مساعد معلومات — المتطلبات جاية من دليل الإجراءات.", voiceUnsupported: "الإملاء بالصوت ما راهوش متوفر في هاد المتصفح.", voiceListening: "راني نسمعلك…", voiceError: "ما قدرناش نكتبو بالصوت. تقدر تكتب سؤالك.", voiceDenied: "المايكرو مرفوض. اسمح بالمايكرو في المتصفح وعاود المحاولة.", voiceNetwork: "خدمة الصوت ما راهيش متوفرة. تقدر تكتب سؤالك.", voiceNoSpeech: "ما سمعنا والو. عاود المحاولة.", micRequesting: "كنطلبو إذن الممايكرو…", micHelpBlocked: "الممايكرو محظور. اسمح بيه عبر أيقونة 🎙 ديال شريط العنوان (ولا من إعدادات المتصفح) وعاود المحاولة.", micHelpFrame: "هاد المعاينة، النافذة حابسة الممايكرو. حل الصفحة في تاب جديد باش تقدر تسمح بيه.", micOpenTab: "حل في تاب جديد", micHelpUnsupported: "ما قدرناش نطلبو الممايكرو من هنا. جرّب متصفح آخر ولا حل الصفحة في تاب جديد.", healthRetrying: "نتحققو من الاتصال…", proceduresUnavailable: "ما قدرناش نحملو دليل الإجراءات.",
      navHome: "الرئيسية", navAssistant: "المساعد", navDossier: "إنشئ ملف", navAgent: "فضاء الموظف", mainNavLabel: "التنقل الرئيسي", navMenuLabel: "حل القائمة", themeToDark: "فعّل الثيم الداكن", themeToLight: "فعّل الثيم الفاتح", skipLink: "مش للمحتوى",
      trustTitle: "علاش سهلة؟", trustCopy: "أداة باش تعاونك تحضّر ملفاتك، مصايبة باش تكون صادقة فواش تعرف وواش ما تعرفش.",
      trust1Title: "إجابات عليها المصادر", trust1Copy: "كل متطلب جاي من دليل الإجراءات، ومعاه المصدر كي يكون متوفر.",
      trust2Title: "الشك واضح", trust2Copy: "المعلومات غير المؤكدة معلَّمة بـ «لازم التأكد». سهلة ما تقولش حتى معلومة كأنها موثقة رسميًا.",
      trust3Title: "وثائقك يبقاو ديالك", trust3Copy: "ملفاتك كتخلص غير باش نحللو ملفك. تقدر تمحي ملفك فأي وقت.",
      trust4Title: "ثلاث لغات، خدمة وحدة", trust4Copy: "الفرنسية والعربية والدارجة: الواجهة تتبدل كاملة، حتى فالقراءة من اليمين لليسار.",
      ctaTitle: "واجد باش تحضّر ملفك؟", ctaCommence: "بدا في دقيقتين: اختار الإجراء، زيد وثائقك وتابع حالة ملفك. الموظفين عندهم فضاء خاص باش يتحققو من الملفات.",
      faqTitle: "أسئلة متكررة",
      faqQ1: "واش سهلة خدمة رسمية؟", faqA1: "لا، سهلة مساعد معلومات. يعاونك تفهم الإجراءات وتحضّر الوثائق، بصح القرار يبقى ديال الإدارة.",
      faqQ2: "واش الذكاء الاصطناعي يصادق على ملفي؟", faqA2: "لا. الذكاء الاصطناعي يشرح ويستخرج المعلومات؛ قواعد تحقق معيّنة تتنفّذ فالخادم هي اللي تحدد حالة ملفك.",
      faqQ3: "واش نقدر نسقسي بلغتي؟", faqA3: "إيه. سهلة تجاوب بالفرنسية والعربية والدارجة. الواجهة تتبدل كاملة للقراءة من اليمين لليسار للعربية والدارجة.",
      askTipsTitle: "كيفاش تسقسي", askTip1: "حدد الإجراء اللي يخصك إلا قدرتي.", askTip2: "سقسي سؤال واحد فالمرة باش تجي إجابة أدق.", askTip3: "ما تكتبش رقم بطاقة الهوية ولا معلومات حساسة.",
      micSettingsLabel: "إعدادات الممايكرو", micSettingsTitle: "إعدادات الممايكرو", micDeviceLabel: "الممايكرو", micDefaultDevice: "الممايكرو الافتراضي", micGainLabel: "مستوى الدخول", micTest: "اختبر الممايكرو", micTesting: "الاختبار راهو جاري — قول كلمة عادية.", micTestStopped: "تكمّل الاختبار.", micTestFailed: "ما قدرناش نوصلو لهذا الممايكرو.", micLevelLabel: "مستوى الممايكرو"
    }
  };

  let language = "fr";
  let procedures = [];
  let healthState = "checking";
  let proceduresError = false;
  let lastAnswer = "";
  let activeAudio = null;
  const $ = (selector) => document.querySelector(selector);
  const healthNotice = $("#health-notice");
  const healthMessage = $("#health-message");
  const form = $("#ask-form");
  const questionInput = $("#question");
  const askButton = $("#ask-button");
  const errorBox = $("#ask-error");
  const answerPanel = $("#answer-panel");
  const answerText = $("#answer-text");
  const answerMeta = $("#answer-meta");
  const requirementList = $("#requirement-list");
  const pageStatus = $("#page-status");
  const procedureSelect = $("#procedure-select");

  const text = (key) => translations[language][key] || translations.fr[key] || key;
  const localize = (value) => {
    if (!value || typeof value !== "object") return "";
    return value[language] || (language === "darija" && value.ar) || value.fr || value.ar || "";
  };

  /* ---------- Theme (light / dark) ---------- */
  const storedTheme = () => {
    try { return localStorage.getItem(THEME_KEY); } catch (_) { return null; }
  };
  const systemTheme = () =>
    window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  const currentTheme = () => (document.documentElement.dataset.theme === "dark" ? "dark" : "light");

  function syncThemeToggle() {
    const button = $("#theme-toggle");
    if (!button) return;
    const theme = currentTheme();
    const label = text(theme === "dark" ? "themeToLight" : "themeToDark");
    button.setAttribute("aria-pressed", String(theme === "dark"));
    button.setAttribute("aria-label", label);
    button.title = label;
  }

  function applyTheme(theme, persist) {
    document.documentElement.dataset.theme = theme === "dark" ? "dark" : "light";
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.content = theme === "dark" ? "#041216" : "#f6f7f4";
    syncThemeToggle();
    if (persist) {
      try { localStorage.setItem(THEME_KEY, theme); } catch (_) { /* private mode */ }
    }
    window.dispatchEvent(new CustomEvent("sahla:theme", { detail: theme }));
  }

  /* ---------- Language ---------- */
  function setLanguage(nextLanguage, speakName) {
    if (!supportedLanguages.includes(nextLanguage)) return;
    language = nextLanguage;
    try { localStorage.setItem(LANG_KEY, nextLanguage); } catch (_) { /* private mode */ }
    const isArabic = nextLanguage !== "fr";
    const langName = nextLanguage === "fr" ? "fr" : "ar";
    document.documentElement.lang = langName;
    document.documentElement.dir = isArabic ? "rtl" : "ltr";
    const titleFr = document.documentElement.dataset.titleFr;
    const titleAr = document.documentElement.dataset.titleAr;
    document.title = nextLanguage === "fr" ? (titleFr || document.title) : (titleAr || titleFr || document.title);
    document.querySelectorAll("[data-i18n]").forEach((node) => {
      const value = text(node.dataset.i18n);
      if (node.dataset.i18n === "privacyNote") node.innerHTML = value;
      else node.textContent = value;
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((node) => {
      node.placeholder = text(node.dataset.i18nPlaceholder);
    });
    document.querySelectorAll("[data-i18n-aria-label]").forEach((node) => {
      node.setAttribute("aria-label", text(node.dataset.i18nAriaLabel));
    });
    document.querySelectorAll("[data-i18n-title]").forEach((node) => {
      node.title = text(node.dataset.i18nTitle);
    });
    document.querySelectorAll("[data-language]").forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.language === nextLanguage));
    });
    const micButton = $("#mic-button");
    if (micButton) micButton.setAttribute("aria-label", text("dictateQuestion"));
    const readAnswer = $("#read-answer");
    if (readAnswer) readAnswer.setAttribute("aria-label", text("readAloud"));
    syncThemeToggle();
    renderHealthStatus();
    if (proceduresError && pageStatus) pageStatus.textContent = text("proceduresUnavailable");
    window.dispatchEvent(new CustomEvent("sahla:language", { detail: nextLanguage }));
    if (speakName && "speechSynthesis" in window) {
      const names = { fr: "Français", ar: "العربية", darija: "الدارجة" };
      window.speechSynthesis.cancel();
      window.speechSynthesis.speak(new SpeechSynthesisUtterance(names[nextLanguage]));
    }
    renderProcedures();
  }

  function localizedError(errorBody) {
    const message = errorBody && errorBody.error && errorBody.error.message;
    return localize(message) || text("questionFailed");
  }

  /* ---------- API ---------- */
  async function request(path, options) {
    const headers = new Headers(options && options.headers ? options.headers : {});
    if (path.startsWith("/cases/")) {
      try {
        const savedCase = JSON.parse(localStorage.getItem("sahla_case") || "null");
        if (savedCase && savedCase.case_token) headers.set("X-Case-Token", savedCase.case_token);
      } catch (_) {
        throw new Error(text("backendUnavailable"));
      }
    }
    if (path.startsWith("/officer/")) {
      const officerToken = sessionStorage.getItem("sahla_officer_token");
      if (officerToken) headers.set("Authorization", "Bearer " + officerToken);
    }
    const controller = new AbortController();
    const timeoutMs = path === "/health" || path === "/procedures" ? 8000 : 50000;
    let timeout;
    const timeoutRequest = new Promise((_, reject) => {
      timeout = setTimeout(() => {
        controller.abort();
        reject(new Error(text("backendUnavailable")));
      }, timeoutMs);
    });
    try {
      const response = await Promise.race([
        fetch(apiBase + path, { ...options, headers, signal: controller.signal }),
        timeoutRequest
      ]);
      if (!response.ok) {
        let body = null;
        try { body = await response.json(); } catch (_) { /* The API may return an empty error body. */ }
        const error = new Error(localizedError(body));
        error.status = response.status;
        error.body = body;
        throw error;
      }
      if (response.status === 204) return null;
      return response.json();
    } finally {
      clearTimeout(timeout);
    }
  }

  async function checkHealth() {
    healthState = "checking";
    renderHealthStatus();
    try {
      const health = await request("/health");
      healthState = health.demo_mode ? "demo" : "healthy";
    } catch (_) {
      healthState = "unavailable";
    }
    renderHealthStatus();
  }

  function renderHealthStatus() {
    if (!healthNotice || !healthMessage) return;
    if (healthState === "healthy") {
      healthNotice.hidden = true;
      return;
    }
    healthNotice.hidden = false;
    healthMessage.textContent = healthState === "demo"
      ? text("demoBanner")
      : healthState === "checking"
        ? text("healthRetrying")
        : text("backendUnavailable");
  }

  function renderProcedures() {
    if (!procedureSelect) return;
    const selected = procedureSelect.value;
    procedureSelect.replaceChildren();
    const allOption = document.createElement("option");
    allOption.value = "";
    allOption.textContent = text("allProcedures");
    procedureSelect.append(allOption);
    procedures.forEach((procedure) => {
      const option = document.createElement("option");
      option.value = procedure.id;
      option.textContent = localize(procedure.title) || procedure.id;
      procedureSelect.append(option);
    });
    if (procedures.some((procedure) => procedure.id === selected)) procedureSelect.value = selected;
  }

  async function loadProcedures() {
    try {
      const data = await request("/procedures");
      if (!Array.isArray(data)) throw new Error(text("proceduresUnavailable"));
      procedures = data;
      proceduresError = false;
      renderProcedures();
      window.dispatchEvent(new CustomEvent("sahla:procedures", { detail: data }));
    } catch (_) {
      proceduresError = true;
      if (pageStatus) pageStatus.textContent = text("proceduresUnavailable");
    }
  }

  /* ---------- Assistant ---------- */
  function appendPill(container, label, className) {
    const pill = document.createElement("span");
    pill.className = "pill" + (className ? " " + className : "");
    pill.textContent = label;
    container.append(pill);
  }

  function renderCitations(requirements, citedIds) {
    if (!requirementList) return;
    requirementList.replaceChildren();
    const cited = requirements.filter((item) => citedIds.includes(item.id));
    cited.forEach((item) => {
      const card = document.createElement("article");
      card.className = "requirement-card";
      const label = document.createElement("div");
      label.className = "requirement-title";
      label.textContent = localize(item.label) || item.document_type;
      card.append(label);
      if (item.source) {
        const sourceLabel = document.createElement("a");
        sourceLabel.className = "requirement-source";
        sourceLabel.textContent = item.source.title || text("citation");
        const sourceUrl = item.source.url;
        if (sourceUrl) {
          try {
            const url = new URL(sourceUrl);
            if (url.protocol === "https:" || url.protocol === "http:") {
              sourceLabel.href = url.href;
              sourceLabel.target = "_blank";
              sourceLabel.rel = "noopener noreferrer";
            } else {
              sourceLabel.setAttribute("aria-disabled", "true");
            }
          } catch (_) {
            sourceLabel.setAttribute("aria-disabled", "true");
          }
        } else {
          sourceLabel.setAttribute("aria-disabled", "true");
        }
        card.append(sourceLabel);
      } else {
        const sourceLabel = document.createElement("span");
        sourceLabel.className = "requirement-source";
        sourceLabel.setAttribute("aria-disabled", "true");
        sourceLabel.textContent = text("sourceUnavailable");
        card.append(sourceLabel);
      }
      if (item.status === "to_verify") {
        const status = document.createElement("div");
        status.className = "requirement-status";
        status.textContent = text("toVerify");
        card.append(status);
      }
      requirementList.append(card);
    });
  }

  async function playAnswer() {
    if (!lastAnswer) return;
    if (activeAudio) {
      activeAudio.pause();
      activeAudio = null;
    }
    try {
      const response = await request("/tts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: lastAnswer, language })
      });
      if (response && response.audio_url) {
        const audioUrl = new URL(response.audio_url, apiBase + "/");
        if (audioUrl.origin !== new URL(apiBase).origin) throw new Error("Invalid audio URL");
        activeAudio = new Audio(audioUrl.href);
        await activeAudio.play();
        return;
      }
    } catch (_) {
      // Use the browser voice when TTS is not configured or unavailable.
    }
    if ("speechSynthesis" in window) {
      const utterance = new SpeechSynthesisUtterance(lastAnswer);
      utterance.lang = language === "fr" ? "fr-FR" : "ar-DZ";
      window.speechSynthesis.cancel();
      window.speechSynthesis.speak(utterance);
    }
  }

  async function answerQuestion(question) {
    const procedureId = (procedureSelect && procedureSelect.value) || null;
    errorBox.hidden = true;
    answerPanel.hidden = true;
    askButton.disabled = true;
    askButton.setAttribute("aria-busy", "true");
    askButton.querySelector("[data-i18n]").textContent = text("loading");
    try {
      const answer = await request("/assistant/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question, language_hint: language, procedure_id: procedureId, want_audio: false })
      });
      lastAnswer = answer.answer || "";
      answerText.textContent = lastAnswer;
      answerMeta.replaceChildren();
      if (answer.demo) appendPill(answerMeta, text("demoLabel"), "pill-demo");
      if (answer.out_of_scope) appendPill(answerMeta, text("askAtCounter"), "");

      let selectedProcedure = procedures.find((item) => item.id === answer.procedure_id);
      if (!selectedProcedure && procedureId) selectedProcedure = procedures.find((item) => item.id === procedureId);
      if (answer.cited_requirement_ids && answer.cited_requirement_ids.length && selectedProcedure) {
        const detail = await request("/procedures/" + encodeURIComponent(selectedProcedure.id));
        renderCitations(detail.requirements || [], answer.cited_requirement_ids);
      } else if (requirementList) {
        requirementList.replaceChildren();
      }
      answerPanel.hidden = false;
      if (answer.audio_url) {
        const audioUrl = new URL(answer.audio_url, apiBase + "/");
        if (audioUrl.origin === new URL(apiBase).origin) {
          activeAudio = new Audio(audioUrl.href);
          activeAudio.play().catch(() => {});
        }
      }
    } catch (error) {
      errorBox.textContent = error.message || text("questionFailed");
      errorBox.hidden = false;
    } finally {
      askButton.disabled = false;
      askButton.removeAttribute("aria-busy");
      askButton.querySelector("[data-i18n]").textContent = text("sendQuestion");
    }
  }

  /* ---------- Bindings (page-guarded) ---------- */
  if (form) {
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const question = questionInput.value.trim();
      if (!question) {
        errorBox.textContent = text("requiredQuestion");
        errorBox.hidden = false;
        questionInput.focus();
        return;
      }
      answerQuestion(question);
    });
  }

  document.querySelectorAll("[data-language]").forEach((button) => {
    button.addEventListener("click", () => setLanguage(button.dataset.language, true));
  });

  const healthRetry = $("#health-retry");
  if (healthRetry) healthRetry.addEventListener("click", checkHealth);

  const readAnswerButton = $("#read-answer");
  if (readAnswerButton) readAnswerButton.addEventListener("click", playAnswer);

  const micButton = $("#mic-button");
  const micHelp = $("#mic-help");
  const micHelpText = $("#mic-help-text");
  const micSettingsButton = $("#mic-settings-button");
  const micSettings = $("#mic-settings");
  const micDevice = $("#mic-device");
  const micGain = $("#mic-gain");
  const micGainOutput = $("#mic-gain-output");
  const micTestButton = $("#mic-test-button");
  const micLevel = $("#mic-level");
  const micLevelBar = $("#mic-level-bar");
  const micSettingsStatus = $("#mic-settings-status");
  let micTestTimer = null;
  let micTestStream = null;
  let micAudioContext = null;
  let micAnimationFrame = null;

  function hideMicHelp() {
    if (micHelp) micHelp.hidden = true;
  }

  function showMicHelp(kind) {
    if (!micHelp || !micHelpText) return;
    const inFrame = window.top !== window.self;
    if (kind === "unsupported") micHelpText.textContent = text("micHelpUnsupported");
    else if (inFrame) micHelpText.textContent = text("micHelpFrame");
    else micHelpText.textContent = text("micHelpBlocked");
    micHelp.hidden = false;
  }

  function selectedMicId() {
    if (!micDevice) return "";
    return micDevice.value || "";
  }

  function micConstraints() {
    const deviceId = selectedMicId();
    return {
      audio: deviceId
        ? { deviceId: { exact: deviceId }, echoCancellation: true, noiseSuppression: true, autoGainControl: true }
        : { echoCancellation: true, noiseSuppression: true, autoGainControl: true }
    };
  }

  async function refreshMicDevices(preferPermission = false) {
    if (!micDevice || !navigator.mediaDevices || !navigator.mediaDevices.enumerateDevices) return;
    try {
      if (preferPermission) {
        const stream = await navigator.mediaDevices.getUserMedia(micConstraints());
        stream.getTracks().forEach((track) => track.stop());
      }
      const devices = await navigator.mediaDevices.enumerateDevices();
      const inputs = devices.filter((device) => device.kind === "audioinput");
      const savedDevice = localStorage.getItem(MIC_DEVICE_KEY) || "";
      micDevice.replaceChildren();
      const defaultOption = document.createElement("option");
      defaultOption.value = "";
      defaultOption.textContent = text("micDefaultDevice");
      micDevice.appendChild(defaultOption);
      inputs.forEach((input, index) => {
        const option = document.createElement("option");
        option.value = input.deviceId;
        option.textContent = input.label || `${text("micDeviceLabel")} ${index + 1}`;
        micDevice.appendChild(option);
      });
      if (savedDevice && inputs.some((input) => input.deviceId === savedDevice)) {
        micDevice.value = savedDevice;
      }
    } catch (_) {
      if (micSettingsStatus) micSettingsStatus.textContent = text("micTestFailed");
    }
  }

  function stopMicTest() {
    if (micAnimationFrame) cancelAnimationFrame(micAnimationFrame);
    micAnimationFrame = null;
    if (micTestTimer) clearTimeout(micTestTimer);
    micTestTimer = null;
    if (micTestStream) micTestStream.getTracks().forEach((track) => track.stop());
    micTestStream = null;
    if (micAudioContext) micAudioContext.close().catch(() => {});
    micAudioContext = null;
  }

  async function testMicrophone() {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      if (micSettingsStatus) micSettingsStatus.textContent = text("micTestFailed");
      return;
    }
    stopMicTest();
    try {
      micTestStream = await navigator.mediaDevices.getUserMedia(micConstraints());
      micAudioContext = new (window.AudioContext || window.webkitAudioContext)();
      const source = micAudioContext.createMediaStreamSource(micTestStream);
      const analyser = micAudioContext.createAnalyser();
      analyser.fftSize = 256;
      source.connect(analyser);
      const samples = new Uint8Array(analyser.frequencyBinCount);
      const gain = micGain ? Number(micGain.value) / 100 : 1;
      if (micSettingsStatus) micSettingsStatus.textContent = text("micTesting");
      const updateLevel = () => {
        analyser.getByteFrequencyData(samples);
        let peak = 0;
        for (let i = 0; i < samples.length; i += 1) peak = Math.max(peak, samples[i]);
        const level = Math.min(100, Math.round((peak / 255) * 100 * gain));
        if (micLevelBar) micLevelBar.style.width = `${level}%`;
        if (micLevel) micLevel.setAttribute("aria-valuenow", String(level));
        micAnimationFrame = requestAnimationFrame(updateLevel);
      };
      updateLevel();
      micTestTimer = setTimeout(() => {
        stopMicTest();
        if (micLevelBar) micLevelBar.style.width = "0%";
        if (micLevel) micLevel.setAttribute("aria-valuenow", "0");
        if (micSettingsStatus) micSettingsStatus.textContent = text("micTestStopped");
      }, 5000);
    } catch (_) {
      stopMicTest();
      if (micSettingsStatus) micSettingsStatus.textContent = text("micTestFailed");
    }
  }

  function startDictation() {
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Recognition) {
      $("#voice-status").textContent = text("voiceUnsupported");
      return;
    }
    const recognition = new Recognition();
    recognition.lang = language === "fr" ? "fr-FR" : "ar-DZ";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;
    $("#voice-status").textContent = text("voiceListening");
    recognition.onresult = (event) => {
      questionInput.value = event.results[0][0].transcript;
      $("#voice-status").textContent = text("voiceHint");
      questionInput.focus();
    };
    recognition.onerror = (event) => {
      const code = event && event.error;
      const key =
        code === "not-allowed" || code === "service-not-allowed" || code === "permission-not-allowed"
          ? "voiceDenied"
          : code === "network"
            ? "voiceNetwork"
            : code === "no-speech" || code === "aborted"
              ? "voiceNoSpeech"
              : "voiceError";
      $("#voice-status").textContent = text(key);
      if (key === "voiceDenied") showMicHelp("denied");
    };
    recognition.onend = () => {
      if ($("#voice-status").textContent === text("voiceListening")) $("#voice-status").textContent = text("voiceHint");
    };
    recognition.start();
  }

  // Ask the browser for microphone permission (this shows the native
  // allow/deny prompt), then start dictation. If permission is blocked
  // (e.g. inside an embedded preview window), show a helper panel with
  // a retry and an "open in a new tab" escape hatch.
  async function requestMicAndDictate() {
    hideMicHelp();
    const status = $("#voice-status");
    if (!window.SpeechRecognition && !window.webkitSpeechRecognition) {
      if (status) status.textContent = text("voiceUnsupported");
      return;
    }
    let state = "prompt";
    try {
      if (navigator.permissions && navigator.permissions.query) {
        const result = await navigator.permissions.query({ name: "microphone" });
        state = result.state;
      }
    } catch (_) {
      state = "prompt";
    }
    if (state === "granted") {
      startDictation();
      return;
    }
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      showMicHelp("unsupported");
      return;
    }
    if (status) status.textContent = text("micRequesting");
    try {
      const stream = await navigator.mediaDevices.getUserMedia(micConstraints());
      stream.getTracks().forEach((track) => track.stop());
      if (status) status.textContent = text("voiceHint");
      startDictation();
    } catch (error) {
      if (status) status.textContent = "";
      showMicHelp(error && error.name ? error.name : "denied");
    }
  }

  if (micButton) {
    micButton.addEventListener("click", () => { requestMicAndDictate(); });
  }
  const micRetry = $("#mic-help-retry");
  if (micRetry) micRetry.addEventListener("click", () => { requestMicAndDictate(); });
  const micOpenTab = $("#mic-help-tab");
  if (micOpenTab) {
    micOpenTab.addEventListener("click", () => {
      window.open(window.location.href, "_blank", "noopener");
    });
  }

  if (micSettingsButton && micSettings) {
    micSettingsButton.addEventListener("click", () => {
      const opening = micSettings.hidden;
      micSettings.hidden = !opening;
      micSettingsButton.setAttribute("aria-expanded", String(opening));
      if (opening) refreshMicDevices(true);
    });
  }
  if (micDevice) {
    micDevice.addEventListener("change", () => {
      localStorage.setItem(MIC_DEVICE_KEY, micDevice.value);
      if (micSettingsStatus) micSettingsStatus.textContent = "";
    });
  }
  if (micGain) {
    const savedGain = localStorage.getItem(MIC_GAIN_KEY);
    if (savedGain !== null) micGain.value = savedGain;
    if (micGainOutput) micGainOutput.textContent = `${micGain.value}%`;
    micGain.addEventListener("input", () => {
      if (micGainOutput) micGainOutput.textContent = `${micGain.value}%`;
      localStorage.setItem(MIC_GAIN_KEY, micGain.value);
    });
  }
  if (micTestButton) micTestButton.addEventListener("click", testMicrophone);
  if (micLevel) micLevel.setAttribute("aria-label", text("micLevelLabel"));

  const themeToggle = $("#theme-toggle");
  if (themeToggle) {
    themeToggle.addEventListener("click", () => {
      applyTheme(currentTheme() === "dark" ? "light" : "dark", true);
    });
  }

  if (window.matchMedia) {
    const media = window.matchMedia("(prefers-color-scheme: dark)");
    const onSystemThemeChange = (event) => {
      if (!storedTheme()) applyTheme(event.matches ? "dark" : "light", false);
    };
    if (media.addEventListener) media.addEventListener("change", onSystemThemeChange);
  }

  /* ---------- Navigation ---------- */
  function initNav() {
    const header = $(".topbar");
    const toggle = $("#nav-toggle");
    const nav = $("#main-nav");
    if (!header || !toggle || !nav) return;
    const close = () => {
      header.classList.remove("nav-open");
      toggle.setAttribute("aria-expanded", "false");
    };
    toggle.addEventListener("click", () => {
      const open = header.classList.toggle("nav-open");
      toggle.setAttribute("aria-expanded", String(open));
    });
    nav.addEventListener("click", (event) => {
      if (event.target.closest("a")) close();
    });
    document.addEventListener("click", (event) => {
      if (!header.contains(event.target)) close();
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") close();
    });
  }

  /* ---------- Scroll reveal ---------- */
  function initReveal() {
    const nodes = Array.from(document.querySelectorAll(".reveal"));
    if (!nodes.length) return;
    const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce || !("IntersectionObserver" in window)) {
      nodes.forEach((node) => node.classList.add("is-visible"));
      return;
    }
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1, rootMargin: "0px 0px -40px 0px" });
    nodes.forEach((node) => observer.observe(node));
  }

  /* ---------- Animated wave background ---------- */
  function initWaves() {
    const canvas = document.getElementById("wave-bg");
    if (!canvas || !canvas.getContext) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const TAU = Math.PI * 2;
    const layers = [
      { yBase: 0.24, amp: 42, waveLen: 620, rate: 0.00020, width: 1.2, alpha: 0.14, glow: false },
      { yBase: 0.32, amp: 50, waveLen: 520, rate: 0.00026, width: 1.0, alpha: 0.20, glow: false },
      { yBase: 0.42, amp: 62, waveLen: 760, rate: 0.00016, width: 2.0, alpha: 0.55, glow: true },
      { yBase: 0.50, amp: 56, waveLen: 600, rate: 0.00023, width: 1.0, alpha: 0.18, glow: false },
      { yBase: 0.63, amp: 68, waveLen: 880, rate: 0.00014, width: 1.5, alpha: 0.22, glow: false },
      { yBase: 0.72, amp: 60, waveLen: 680, rate: 0.00022, width: 0.9, alpha: 0.15, glow: false },
      { yBase: 0.85, amp: 48, waveLen: 940, rate: 0.00012, width: 1.1, alpha: 0.11, glow: false }
    ];

    let width = 0;
    let height = 0;
    let phase = Math.random() * 4000;
    let lastFrame = 0;
    let rafId = 0;

    const palette = () =>
      currentTheme() === "dark"
        ? { base: "46, 196, 130", hi: "150, 245, 190", wash: 0.13 }
        : { base: "16, 128, 88", hi: "16, 150, 100", wash: 0.07 };

    function resize() {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      width = window.innerWidth;
      height = window.innerHeight;
      canvas.width = Math.max(1, Math.round(width * dpr));
      canvas.height = Math.max(1, Math.round(height * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function draw() {
      const p = palette();
      ctx.clearRect(0, 0, width, height);

      const wash = ctx.createRadialGradient(width * 0.82, height * 0.08, 30, width * 0.82, height * 0.08, Math.max(width, height) * 0.95);
      wash.addColorStop(0, `rgba(${p.base}, ${p.wash})`);
      wash.addColorStop(1, "rgba(0, 0, 0, 0)");
      ctx.fillStyle = wash;
      ctx.fillRect(0, 0, width, height);

      layers.forEach((layer, index) => {
        ctx.beginPath();
        const step = 7;
        for (let x = 0; x <= width + step; x += step) {
          const y =
            layer.yBase * height +
            Math.sin((x / layer.waveLen) * TAU + phase * layer.rate + index * 1.7) * layer.amp +
            Math.sin((x / (layer.waveLen * 0.38)) * TAU + phase * layer.rate * 1.6 + index) * layer.amp * 0.35;
          if (x === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        const color = layer.glow ? p.hi : p.base;
        const alpha = layer.glow ? layer.alpha : layer.alpha;
        ctx.strokeStyle = `rgba(${color}, ${alpha})`;
        ctx.lineWidth = layer.width;
        if (layer.glow || layer.alpha >= 0.2) {
          ctx.shadowColor = `rgba(${p.base}, 0.9)`;
          ctx.shadowBlur = layer.glow ? 16 : 7;
        }
        ctx.stroke();
        ctx.shadowBlur = 0;
      });
    }

    function frame(now) {
      rafId = window.requestAnimationFrame(frame);
      if (document.hidden) return;
      if (now - lastFrame < 33) return;
      const delta = lastFrame ? Math.min(now - lastFrame, 64) : 16;
      lastFrame = now;
      phase += delta;
      draw();
    }

    resize();
    draw();

    if (!reduce) {
      rafId = window.requestAnimationFrame(frame);
    } else {
      // Static waves: repaint when the theme changes.
      window.addEventListener("sahla:theme", draw);
    }

    let resizeTimer = null;
    window.addEventListener("resize", () => {
      window.clearTimeout(resizeTimer);
      resizeTimer = window.setTimeout(() => {
        resize();
        draw();
      }, 150);
    });

    document.addEventListener("visibilitychange", () => {
      lastFrame = 0;
    });
  }

  /* ---------- Boot ---------- */
  const savedLanguage = (() => {
    try { return localStorage.getItem(LANG_KEY); } catch (_) { return null; }
  })();

  applyTheme(storedTheme() || systemTheme(), false);
  initNav();
  initReveal();
  initWaves();

  window.SAHLA = {
    apiBase,
    request,
    localize,
    text,
    getLanguage: () => language
  };
  window.dispatchEvent(new CustomEvent("sahla:ready"));
  setLanguage(supportedLanguages.includes(savedLanguage) ? savedLanguage : "fr", false);
  checkHealth();
  loadProcedures();
})();
