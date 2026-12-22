import type { TranslationDictionary } from "../types";

export const ar: TranslationDictionary = {
  brand: {
    name: "ANVESHAK AI",
    tagline: "تحقق مدعوم بالأدلة",
    footerPrincipal:
      "يشرح ANVESHAK AI الأدلة بدلاً من اختلاق اليقين.",
    footerSeparation:
      "تبقى الإشارات اللغوية منفصلة تمامًا عن أحكام الحقائق.",
  },
  selector: {
    interfaceLabel: "لغة الواجهة",
    reportLabel: "لغة التقرير",
    searchPlaceholder: "ابحث عن اللغة بالاسم أو الرمز…",
    popularHeading: "اللغات الشائعة",
    regions: {
      indian: "اللغات الهندية",
      european: "اللغات الأوروبية",
      international: "لغات دولية أخرى",
    },
    noResults: "لم يتم العثور على لغات مطابقة.",
    currentBadge: "محددة",
    rtlBadge: "RTL",
    translationComplete: "واجهة كاملة",
    translationComingSoon: "قريبًا",
    fallbackNoticeTitle: "ترجمة الواجهة غير مكتملة بعد",
    fallbackNoticeBody:
      "موجودة في سجلنا العالمي، لكن ترجمتها الكاملة لا تزال قيد التطوير. تُعرض تسميات الواجهة مؤقتًا باللغة الإنجليزية. لا يزال بإمكانك إرسال الرسائل وطلب التقارير بأي لغة.",
    close: "إغلاق",
    changeLanguage: "اللغة",
    modelCompatibilityNote:
      "تعتمد جودة التقرير على دعم نموذج Groq للغة المحددة. يرجى اختبار اللغات غير الإنجليزية بشكل منفصل.",
  },
  home: {
    heroLine1: "افهم الرسالة.",
    heroLine2: "تحقق من الادعاء.",
    heroDescription:
      "الصق أي رسالة واتساب معاد توجيهها أو اقتباس أو إعلان. يقوم ANVESHAK AI بتحليلها والتحقق من قائلها والبحث عن مصادر موثوقة وشرح النتائج ببساطة.",
    pillars: {
      multilingual: {
        title: "فهم متعدد اللغات",
        description:
          "يكتشف لغة الرسالة تلقائيًا مع الحفاظ على النص الأصلي كما هو.",
      },
      separation: {
        title: "فصل الحقائق عن الآراء",
        description:
          "يقسّم الرسائل المختلطة إلى ادعاءات واقعية ونسب أقوال وآراء لتقييم كل منها بشكل مستقل.",
      },
      evidence: {
        title: "أدلة قابلة للتتبع",
        description:
          "يبحث في المصادر الموثوقة ويعرض روابط قابلة للنقر — أو يضع علامة غير متحقق منه عند نقص الأدلة.",
      },
      tone: {
        title: "النبرة ≠ الحقيقة",
        description:
          "يحدد الاستعجال والخوف وضغط إعادة التوجيه كإشارات تواصل فقط وليس كدليل على الكذب.",
      },
    },
  },
  input: {
    label: "الصق الرسالة المعاد توجيهها (بأي لغة)",
    placeholder:
      "مثال: الصق أي رسالة واتساب أو ادعاء إخباري أو تصريح سياسي أو إعلان حكومي هنا…",
    submit: "تحقق من الرسالة",
    submitting: "جارٍ بدء التحقيق…",
    emptyError: "يرجى لصق رسالة واتساب أو رسالة معاد توجيهها للتحقيق فيها.",
    submitError: "تعذر بدء التحقيق. يرجى التأكد من تشغيل الخادم الخلفي.",
    samplesLabel: "جرّب مثالاً:",
    samples: {
      en: "الإنجليزية — إعلان حكومي",
      kn: "الكانادا — حواسيب مجانية",
      hi: "الهندية — ادعاء صحي",
    },
  },
  progress: {
    title: "جارٍ التحقيق في الرسالة…",
    description:
      "نفصل النبرة اللغوية عن الادعاءات الواقعية ونبحث في المصادر الموثوقة للتحقق من كل استشهاد.",
    stages: {
      queued: "في انتظار بدء التحقيق",
      interpreting_message: "فهم اللغة والسياق",
      analyzing_language_and_tone: "تحليل العبارات والنبرة وأنماط الإقناع",
      extracting_statements: "استخراج العبارات والادعاءات الفردية",
      classifying_statements: "فصل الحقائق والنسب والآراء",
      verifying_attributions: "التحقق من مصادر الأقوال المنسوبة",
      researching_claims: "البحث عن أدلة موثوقة",
      extracting_articles: "قراءة المقاطع ذات الصلة من المصادر",
      evaluating_evidence: "تقييم الأدلة المؤيدة والمعارضة",
      generating_verdict: "تحديد الأحكام المدعومة بالأدلة",
      generating_report: "إعداد التقرير المبسط والمراجع",
    },
  },
  report: {
    newInvestigation: "تحقيق جديد",
    modelLabel: "النموذج",
    promptVersionLabel: "الإصدار v",
    loadErrorTitle: "تعذر استرجاع التحقيق",
    loadErrorFallback: "تعذر تحميل حالة التحقيق.",
    returnHome: "العودة إلى الرئيسية",
    failedTitle: "تعذر إكمال التحقيق",
    failedFallback: "حدث خطأ غير متوقع أثناء معالجة الرسالة.",
    tryAnother: "جرّب رسالة أخرى",
    originalMessageTitle: "الرسالة الأصلية المرسلة",
    linguisticBannerTitle: "التحليل اللغوي منفصل عن التحقق من الحقائق.",
    linguisticBannerBody:
      "تُظهر النبرة العاطفية والعبارات الإقناعية أسلوب كتابة الرسالة فقط — وليس ما إذا كانت ادعاءاتها صحيحة أم خاطئة.",
  },
  verdict: {
    overallAssessment: "التقييم العام",
    detectedLabel: "اللغة المكتشفة",
    reportLabel: "التقرير",
    subjectLabel: "الموضوع",
    recommendationLabel: "التوصية",
    statuses: {
      TRUE: { label: "صحيح", subtitle: "مدعوم بأدلة موثوقة" },
      FALSE: { label: "خاطئ", subtitle: "تتناقض معه أدلة موثوقة" },
      PARTIALLY_TRUE: {
        label: "صحيح جزئيًا",
        subtitle: "يتضمن عناصر دقيقة وأخرى غير دقيقة",
      },
      MISLEADING: {
        label: "مضلل",
        subtitle: "يفتقر إلى سياق مهم أو إطار دقيق",
      },
      MIXED: {
        label: "مختلط",
        subtitle: "يحتوي على عدة ادعاءات بنتائج تحقق مختلفة",
      },
      OPINION: {
        label: "رأي",
        subtitle: "وجهة نظر شخصية وليس حقيقة قابلة للتحقق",
      },
      UNVERIFIED: {
        label: "غير متحقق منه",
        subtitle: "لا توجد أدلة موثوقة كافية لإثبات الدقة",
      },
    },
  },
  attribution: {
    title: "التحقق من النسبة",
    description:
      "يتحقق مما إذا كانت العبارات المنسوبة قد صدرت فعليًا عن الشخص أو الجهة المذكورة. عبارة «غير متحقق منه» لا تثبت أن التصريح لم يُقل أبدًا.",
    attributedTo: "منسوب إلى",
  },
  claims: {
    title: "تحليل كل ادعاء على حدة",
    description:
      "يتم تصنيف كل عبارة مستخرجة بشكل مستقل. لا تُمنح الآراء أحكام صحيح/خاطئ.",
    empty: "لم يتم استخراج عبارات فردية من هذه الرسالة.",
    evidencePrefix: "الدليل",
  },
  emotion: {
    title: "إشارات النبرة العاطفية",
    description:
      "تعكس النبرة الظاهرة في النص فقط — وليس مشاعر المرسل ولا حكمًا على الحقيقة.",
    empty: "لم يتم رصد إشارات عاطفية قوية.",
    intensitySuffix: "الشدة",
  },
  phrases: {
    title: "العبارات الحساسة وأنماط الإقناع",
    description:
      "مؤشرات لمخاطر التواصل فقط. الاستعجال أو ضغط إعادة التوجيه لا يثبت تلقائيًا أن الادعاء خاطئ.",
    empty: "لم يتم رصد عبارات إقناعية مشبوهة أو أنماط ضغط لإعادة التوجيه.",
    flaggedHeading: "العبارات المرصودة",
    patternsHeading: "الأنماط السلوكية",
  },
  evidence: {
    supports: "يدعم",
    contradicts: "يعارض",
    contextual: "سياقي",
    publishedLabel: "تاريخ النشر",
    limitedExtract: "مقتطف محدود (ملخص بحث فقط)",
    unknownPublisher: "مصدر",
  },
  citations: {
    title: "المصادر والمراجع",
    description:
      "تم استرجاع كل مصدر قابل للنقر أدناه مباشرة أثناء هذا التحقيق دون اختلاق أي روابط.",
    empty:
      "لم يتم استرجاع مصادر خارجية لهذا التحقيق. تُوسَم الادعاءات التي تفتقر إلى أدلة موثوقة بأنها غير محققة.",
  },
  media: {
    modes: {
      text: "تحقيق نصي",
      image: "تحقيق صورة",
      video: "تحقيق فيديو",
    },
    dropImage: "اسحب الصورة وأفلتها هنا، أو انقر للاختيار",
    dropVideo: "اسحب الفيديو وأفلته هنا، أو انقر للاختيار",
    formatsImage: "JPG, JPEG, PNG, WEBP · بحد أقصى 15 ميجابايت",
    formatsVideo: "MP4, MOV, WEBM · بحد أقصى 100 ميجابايت · 5 دقائق",
    accompanyingLabel: "الرسالة أو الادعاء المرفق (اختياري)",
    accompanyingPlaceholder:
      "الصق وصف واتساب أو الادعاء المتداول مع هذه الصورة أو الفيديو…",
    submitImage: "تحقق من الصورة",
    submitVideo: "تحقق من الفيديو",
    uploading: "جارٍ رفع الوسائط والتحقق منها…",
    missingFileError: "يرجى اختيار ملف للتحقيق فيه.",
    removeFile: "إزالة",
    processingTitle: "جارٍ التحقيق في الوسائط…",
    processingDescription:
      "يتم تقييم البيانات الوصفية والموثوقية والمحتوى المرئي والصوتي والسياق والادعاءات الواقعية بشكل منفصل.",
    dimensionsHeading: "التقييم النهائي متعدد الأبعاد",
    dimensions: {
      authenticity: "موثوقية الوسائط",
      context: "دقة السياق",
      claims: "دقة الادعاءات",
      attribution: "دقة النسبة",
      provenance: "حالة المصدر والأصل",
    },
    mediaInfoTitle: "معلومات الوسائط",
    authenticityTitle: "موثوقية الوسائط والأصل",
    contextTitle: "التحقق من السياق",
    timelineTitle: "الجدول الزمني للفيديو",
    ocrTitle: "النص المرئي المستخرج (OCR)",
    transcriptTitle: "تفريغ الكلام الصوتي",
    crossModalTitle: "إشارات الاتساق بين الوسائط",
    noEarlierMatches: "لم يتم إثبات أي ظهور سابق مطابق.",
    limitationsHeading: "القيود المعروفة",
    notAssessedNote:
      "تُرجع أجهزة الكشف المتخصصة غير المتوفرة الحالة NOT_ASSESSED بدلاً من اختلاق درجات.",
  },
};
