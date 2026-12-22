import type { TranslationDictionary } from "../types";

export const ur: TranslationDictionary = {
  brand: {
    name: "ANVESHAK AI",
    tagline: "شواہد پر مبنی تصدیق",
    footerPrincipal:
      "ANVESHAK AI یقین گھڑنے کے بجائے شواہد کی وضاحت کرتا ہے۔",
    footerSeparation:
      "لسانی اشاروں کو حقائق پر مبنی فیصلوں سے الگ رکھا جاتا ہے۔",
  },
  selector: {
    interfaceLabel: "انٹرفیس زبان",
    reportLabel: "رپورٹ زبان",
    searchPlaceholder: "نام یا کوڈ سے زبان تلاش کریں…",
    popularHeading: "مقبول زبانیں",
    regions: {
      indian: "ہندوستانی زبانیں",
      european: "یورپی زبانیں",
      international: "دیگر بین الاقوامی زبانیں",
    },
    noResults: "کوئی مطابقت رکھنے والی زبان نہیں ملی۔",
    currentBadge: "منتخب",
    rtlBadge: "RTL",
    translationComplete: "مکمل UI",
    translationComingSoon: "جلد دستیاب",
    fallbackNoticeTitle: "انٹرفیس ترجمہ ابھی مکمل نہیں ہے",
    fallbackNoticeBody:
      "ہماری عالمی فہرست میں شامل ہے، لیکن اس کا مکمل انٹرفیس ترجمہ ابھی جاری ہے۔ انٹرفیس لیبل عارضی طور پر انگریزی میں دکھائے جا رہے ہیں۔ آپ کسی بھی زبان میں پیغام بھیج سکتے ہیں اور رپورٹ طلب کر سکتے ہیں۔",
    close: "بند کریں",
    changeLanguage: "زبان",
    modelCompatibilityNote:
      "رپورٹ کا معیار منتخب زبان کے لیے Groq ماڈل کی معاونت پر منحصر ہے۔",
  },
  home: {
    heroLine1: "پیغام کو سمجھیں۔",
    heroLine2: "دعوے کی تحقیق کریں۔",
    heroDescription:
      "کوئی بھی فارورڈ کیا گیا واٹس ایپ پیغام، اقتباس یا اعلان پیسٹ کریں۔ ANVESHAK AI اس کا تجزیہ کرتا ہے، ذریعے کی تصدیق کرتا ہے اور سادہ زبان میں نتائج سمجھاتا ہے۔",
    pillars: {
      multilingual: {
        title: "کثیر اللسانی فہم",
        description:
          "اصل الفاظ کو محفوظ رکھتے ہوئے پیغام کی زبان خودکار طور پر پہچانتا ہے۔",
      },
      separation: {
        title: "حقائق اور رائے الگ",
        description:
          "مخلوط پیغامات کو حقائق، منسوب بیانات اور آراء میں تقسیم کرتا ہے۔",
      },
      evidence: {
        title: "قابلِ تصدیق شواہد",
        description:
          "معتبر ذرائع تلاش کر کے قابلِ کلک حوالہ جات فراہم کرتا ہے — یا ناکافی شواہد پر غیر تصدیق شدہ قرار دیتا ہے۔",
      },
      tone: {
        title: "لہجہ ≠ سچائی",
        description:
          "جلد بازی، خوف اور فارورڈ دباؤ کو صرف ترسیلی اشارے سمجھتا ہے، جھوٹ کا ثبوت نہیں۔",
      },
    },
  },
  input: {
    label: "فارورڈ پیغام پیسٹ کریں (کسی بھی زبان میں)",
    placeholder:
      "مثال: کوئی بھی واٹس ایپ پیغام، خبری دعویٰ، سیاسی بیان یا سرکاری اعلان یہاں پیسٹ کریں…",
    submit: "پیغام کی تحقیق کریں",
    submitting: "تحقیق شروع ہو رہی ہے…",
    emptyError: "براہ کرم تحقیق کے لیے واٹس ایپ یا فارورڈ پیغام پیسٹ کریں۔",
    submitError:
      "تحقیق شروع نہ ہو سکی۔ براہ کرم چیک کریں کہ بیک اینڈ چل رہا ہے۔",
    samplesLabel: "نمونہ آزمائیں:",
    samples: {
      en: "انگریزی — سرکاری دعویٰ",
      kn: "کنڑ — مفت لیپ ٹاپ",
      hi: "ہندی — صحت سے متعلق دعویٰ",
    },
  },
  progress: {
    title: "پیغام کی تحقیق جاری ہے…",
    description:
      "ہم لسانی لہجے کو حقائق پر مبنی دعووں سے الگ کر کے معتبر ذرائع کی جانچ کر رہے ہیں۔",
    stages: {
      queued: "تحقیق کے لیے قطار میں",
      interpreting_message: "زبان اور سیاق و سباق سمجھا جا رہا ہے",
      analyzing_language_and_tone: "فقروں، لہجے اور ترغیبی انداز کا تجزیہ",
      extracting_statements: "انفرادی بیانات اور دعوے نکالے جا رہے ہیں",
      classifying_statements: "حقائق، منسوب اقوال اور آراء کی درجہ بندی",
      verifying_attributions: "منسوب بیانات کے ذرائع کی تصدیق",
      researching_claims: "معتبر شواہد کی تلاش",
      extracting_articles: "متعلقہ مضامین کے اقتباسات کا مطالعہ",
      evaluating_evidence: "حمایتی اور مخالف شواہد کا جائزہ",
      generating_verdict: "شواہد پر مبنی فیصلوں کا تعین",
      generating_report: "سادہ زبان میں رپورٹ اور حوالہ جات کی تیاری",
    },
  },
  report: {
    newInvestigation: "نئی تحقیق",
    modelLabel: "ماڈل",
    promptVersionLabel: "پرامپٹ v",
    loadErrorTitle: "تحقیق حاصل نہیں کی جا سکی",
    loadErrorFallback: "تحقیق کی کیفیت لوڈ نہیں ہو سکی۔",
    returnHome: "ہوم پر واپس جائیں",
    failedTitle: "تحقیق مکمل نہیں ہو سکی",
    failedFallback: "پیغام پر عمل کرتے وقت غیر متوقع خرابی پیش آئی۔",
    tryAnother: "کوئی اور پیغام آزمائیں",
    originalMessageTitle: "اصل ارسال کردہ پیغام",
    linguisticBannerTitle: "لسانی تجزیہ حقائق کی تصدیق سے الگ ہے۔",
    linguisticBannerBody:
      "جذباتی لہجہ اور ترغیبی الفاظ صرف لکھنے کے انداز کو ظاہر کرتے ہیں — یہ نہیں کہ دعویٰ سچ ہے یا جھوٹ۔",
  },
  verdict: {
    overallAssessment: "مجموعی جائزہ",
    detectedLabel: "شناخت شدہ زبان",
    reportLabel: "رپورٹ",
    subjectLabel: "موضوع",
    recommendationLabel: "تجویز",
    statuses: {
      TRUE: { label: "درست", subtitle: "معتبر شواہد سے تائید شدہ" },
      FALSE: { label: "غلط", subtitle: "معتبر شواہد اس کی تردید کرتے ہیں" },
      PARTIALLY_TRUE: {
        label: "جزوی طور پر درست",
        subtitle: "اس میں درست اور غیر درست دونوں عناصر شامل ہیں",
      },
      MISLEADING: {
        label: "گمراہ کن",
        subtitle: "اہم سیاق و سباق یا تفصیلات غائب ہیں",
      },
      MIXED: {
        label: "مخلوط",
        subtitle: "متعدد دعووں کے مختلف نتائج برآمد ہوئے ہیں",
      },
      OPINION: {
        label: "رائے",
        subtitle: "یہ قابلِ تصدیق حقیقت کے بجائے ذاتی نقطۂ نظر ہے",
      },
      UNVERIFIED: {
        label: "غیر تصدیق شدہ",
        subtitle: "درستگی ثابت کرنے کے لیے کافی شواہد موجود نہیں",
      },
    },
  },
  attribution: {
    title: "منسوب بیان کی تصدیق",
    description:
      "جانچتا ہے کہ آیا نقل کردہ بیان واقعی اسی شخص یا ادارے نے دیا تھا۔",
    attributedTo: "منسوب کردہ",
  },
  claims: {
    title: "دعویٰ بہ دعویٰ تجزیہ",
    description:
      "ہر نکالے گئے بیان کی الگ درجہ بندی کی جاتی ہے۔ آراء کو درست یا غلط قرار نہیں دیا جاتا۔",
    empty: "اس پیغام سے کوئی انفرادی بیان نہیں نکالا گیا۔",
    evidencePrefix: "ثبوت",
  },
  emotion: {
    title: "جذباتی لہجے کے اشارے",
    description:
      "صرف متن میں موجود لہجے کی عکاسی کرتا ہے — بھیجنے والے کے جذبات یا سچائی کا فیصلہ نہیں۔",
    empty: "کوئی شدید جذباتی اشارہ نہیں ملا۔",
    intensitySuffix: "شدت",
  },
  phrases: {
    title: "اہم فقرات اور ترغیبی انداز",
    description:
      "صرف ترسیلی خطرے کے اشارے۔ جلد بازی یا فارورڈ دباؤ کسی دعوے کو خودبخود غلط ثابت نہیں کرتا۔",
    empty: "کوئی مشتبہ ترغیبی فقرہ یا دباؤ والا انداز نہیں ملا۔",
    flaggedHeading: "نشان زد فقرات",
    patternsHeading: "رویے کے انداز",
  },
  evidence: {
    supports: "تائید کرتا ہے",
    contradicts: "تردید کرتا ہے",
    contextual: "سیاقی",
    publishedLabel: "اشاعت",
    limitedExtract: "محدود اقتباس (صرف خلاصہ)",
    unknownPublisher: "ذریعہ",
  },
  citations: {
    title: "ذرائع اور حوالہ جات",
    description:
      "ذیل میں ہر قابلِ کلک ذریعہ براہِ راست اس تحقیق کے دوران حاصل کیا گیا ہے۔",
    empty:
      "اس تحقیق کے لیے کوئی بیرونی ذرائع دستیاب نہیں ہوئے۔ شواہد کے بغیر دعووں کو غیر تصدیق شدہ قرار دیا گیا ہے۔",
  },
  media: {
    modes: {
      text: "تحریری تحقیق",
      image: "تصویری تحقیق",
      video: "ویڈیو تحقیق",
    },
    dropImage: "تصویر یہاں ڈریگ اینڈ ڈراپ کریں یا منتخب کرنے کے لیے کلک کریں",
    dropVideo: "ویڈیو یہاں ڈریگ اینڈ ڈراپ کریں یا منتخب کرنے کے لیے کلک کریں",
    formatsImage: "JPG, JPEG, PNG, WEBP · زیادہ سے زیادہ 15 MB",
    formatsVideo: "MP4, MOV, WEBM · زیادہ سے زیادہ 100 MB · 5 منٹ",
    accompanyingLabel: "منسلک پیغام یا دعویٰ (اختیاری)",
    accompanyingPlaceholder:
      "اس تصویر یا ویڈیو کے ساتھ گردش کرنے والا واٹس ایپ پیغام یا دعویٰ پیسٹ کریں…",
    submitImage: "تصویر کی تحقیق کریں",
    submitVideo: "ویڈیو کی تحقیق کریں",
    uploading: "میڈیا اپ لوڈ اور تصدیق ہو رہی ہے…",
    missingFileError: "براہ کرم تحقیق کے لیے فائل منتخب کریں۔",
    removeFile: "ہٹائیں",
    processingTitle: "میڈیا کی تحقیق جاری ہے…",
    processingDescription:
      "میٹا ڈیٹا، اصلیت، بصری/آڈیو مواد، سیاق و سباق اور حقائق پر مبنی دعووں کا الگ الگ جائزہ لیا جا رہا ہے۔",
    dimensionsHeading: "حتمی کثیر جہتی جائزہ",
    dimensions: {
      authenticity: "میڈیا کی اصلیت",
      context: "سیاق و سباق کی درستگی",
      claims: "دعووں کی درستگی",
      attribution: "نسبت کی درستگی",
      provenance: "ماخذ کی حیثیت",
    },
    mediaInfoTitle: "میڈیا کی معلومات",
    authenticityTitle: "میڈیا کی اصلیت اور ماخذ",
    contextTitle: "سیاق و سباق کی تصدیق",
    timelineTitle: "ویڈیو ٹائم لائن",
    ocrTitle: "نکالا گیا بصری متن (OCR)",
    transcriptTitle: "تقریر کی تحریر",
    crossModalTitle: "کراس ماڈل مطابقت کے اشارے",
    noEarlierMatches: "کوئی سابقہ مطابق ظہور ثابت نہیں ہوا۔",
    limitationsHeading: "معلوم حدود",
    notAssessedNote:
      "خصوصی ڈیٹیکٹر دستیاب نہ ہونے پر فرضی اسکور کے بجائے NOT_ASSESSED دکھایا جاتا ہے۔",
  },
};
