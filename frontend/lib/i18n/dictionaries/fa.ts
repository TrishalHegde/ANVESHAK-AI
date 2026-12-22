import type { TranslationDictionary } from "../types";

export const fa: TranslationDictionary = {
  brand: {
    name: "ANVESHAK AI",
    tagline: "راستی‌آزمایی مبتنی بر شواهد",
    footerPrincipal:
      "ANVESHAK AI به‌جای ساختن قطعیت، شواهد را توضیح می‌دهد.",
    footerSeparation:
      "نشانه‌های زبانی از داوری‌های واقعی جدا نگه داشته می‌شوند.",
  },
  selector: {
    interfaceLabel: "زبان رابط کاربری",
    reportLabel: "زبان گزارش",
    searchPlaceholder: "جستجوی زبان با نام یا کد…",
    popularHeading: "زبان‌های محبوب",
    regions: {
      indian: "زبان‌های هندی",
      european: "زبان‌های اروپایی",
      international: "سایر زبان‌های بین‌المللی",
    },
    noResults: "هیچ زبان مطابقی یافت نشد.",
    currentBadge: "انتخاب‌شده",
    rtlBadge: "RTL",
    translationComplete: "رابط کامل",
    translationComingSoon: "به‌زودی",
    fallbackNoticeTitle: "ترجمه رابط کاربری هنوز کامل نشده است",
    fallbackNoticeBody:
      "در فهرست جهانی ما قرار دارد، اما ترجمه کامل رابط آن هنوز در حال تکمیل است. برچسب‌های رابط موقتاً به زبان انگلیسی نمایش داده می‌شوند. همچنان می‌توانید پیام‌ها را به هر زبانی ارسال کرده و گزارش درخواست کنید.",
    close: "بستن",
    changeLanguage: "زبان",
    modelCompatibilityNote:
      "کیفیت گزارش به پشتیبانی مدل Groq از زبان انتخاب‌شده بستگی دارد.",
  },
  home: {
    heroLine1: "پیام را درک کنید.",
    heroLine2: "ادعا را بررسی کنید.",
    heroDescription:
      "هر پیام فورواردشده واتساپ، نقل‌قول یا اطلاعیه را اینجا قرار دهید. ANVESHAK AI آن را تحلیل می‌کند، گوینده را بررسی می‌کند و نتایج را به زبان ساده توضیح می‌دهد.",
    pillars: {
      multilingual: {
        title: "درک چندزبانه",
        description:
          "زبان پیام ارسالی را به‌طور خودکار شناسایی کرده و متن اصلی را حفظ می‌کند.",
      },
      separation: {
        title: "تفکیک واقعیت از نظر",
        description:
          "پیام‌های ترکیبی را به ادعاهای واقعی، نقل‌قول‌ها و نظرات تفکیک می‌کند.",
      },
      evidence: {
        title: "شواهد قابل ردیابی",
        description:
          "منابع معتبر را جستجو کرده و لینک‌های قابل کلیک ارائه می‌دهد — یا در نبود شواهد کافی آن را تأییدنشده اعلام می‌کند.",
      },
      tone: {
        title: "لحن ≠ حقیقت",
        description:
          "فوریت، ترس و فشار برای بازنشر را فقط نشانه‌های ارتباطی می‌داند، نه دلیل نادرستی.",
      },
    },
  },
  input: {
    label: "پیام فورواردشده را وارد کنید (به هر زبانی)",
    placeholder:
      "مثال: هر پیام واتساپ، ادعای خبری، نقل‌قول سیاسی یا اطلاعیه دولتی را اینجا قرار دهید…",
    submit: "بررسی پیام",
    submitting: "در حال آغاز بررسی…",
    emptyError: "لطفاً یک پیام واتساپ یا فورواردشده را برای بررسی وارد کنید.",
    submitError: "شروع بررسی ممکن نشد. لطفاً فعال بودن سرور را بررسی کنید.",
    samplesLabel: "امتحان یک نمونه:",
    samples: {
      en: "انگلیسی — ادعای دولتی",
      kn: "کانادا — لپ‌تاپ رایگان",
      hi: "هندی — ادعای سلامت",
    },
  },
  progress: {
    title: "در حال بررسی پیام…",
    description:
      "ما لحن زبانی را از ادعاهای واقعی جدا می‌کنیم و منابع معتبر را برای راستی‌آزمایی جستجو می‌کنیم.",
    stages: {
      queued: "در صف بررسی",
      interpreting_message: "درک زبان و زمینه پیام",
      analyzing_language_and_tone: "تحلیل عبارات، لحن و الگوهای اقناعی",
      extracting_statements: "استخراج جملات و ادعاهای مستقل",
      classifying_statements: "تفکیک حقایق، نقل‌قول‌ها و نظرات",
      verifying_attributions: "بررسی منابع نقل‌قول‌ها",
      researching_claims: "جستجوی شواهد معتبر",
      extracting_articles: "مطالعه بخش‌های مرتبط از منابع",
      evaluating_evidence: "ارزیابی شواهد موافق و مخالف",
      generating_verdict: "تعیین نتایج مبتنی بر شواهد",
      generating_report: "تهیه گزارش ساده و منابع",
    },
  },
  report: {
    newInvestigation: "بررسی جدید",
    modelLabel: "مدل",
    promptVersionLabel: "پرامپت v",
    loadErrorTitle: "دریافت گزارش ممکن نشد",
    loadErrorFallback: "بارگذاری وضعیت بررسی ممکن نشد.",
    returnHome: "بازگشت به خانه",
    failedTitle: "بررسی تکمیل نشد",
    failedFallback: "هنگام پردازش پیام خطای غیرمنتظره‌ای رخ داد.",
    tryAnother: "پیام دیگری امتحان کنید",
    originalMessageTitle: "پیام اصلی ارسالی",
    linguisticBannerTitle: "تحلیل زبانی از راستی‌آزمایی جدا است.",
    linguisticBannerBody:
      "لحن احساسی و عبارات اقناعی فقط سبک نگارش پیام را نشان می‌دهند — نه درست یا نادرست بودن ادعاها را.",
  },
  verdict: {
    overallAssessment: "ارزیابی کلی",
    detectedLabel: "زبان شناسایی‌شده",
    reportLabel: "گزارش",
    subjectLabel: "موضوع",
    recommendationLabel: "توصیه",
    statuses: {
      TRUE: { label: "درست", subtitle: "پشتیبانی‌شده با شواهد معتبر" },
      FALSE: { label: "نادرست", subtitle: "ردشده با شواهد معتبر" },
      PARTIALLY_TRUE: {
        label: "تا حدی درست",
        subtitle: "شامل بخش‌های درست و نادرست است",
      },
      MISLEADING: {
        label: "گمراه‌کننده",
        subtitle: "زمینه یا جزئیات مهم حذف شده‌اند",
      },
      MIXED: {
        label: "ترکیبی",
        subtitle: "شامل چندین ادعا با نتایج متفاوت است",
      },
      OPINION: {
        label: "نظر",
        subtitle: "دیدگاه شخصی است، نه واقعیت قابل راستی‌آزمایی",
      },
      UNVERIFIED: {
        label: "تأییدنشده",
        subtitle: "شواهد معتبر کافی برای اثبات دقت وجود ندارد",
      },
    },
  },
  attribution: {
    title: "راستی‌آزمایی انتساب",
    description:
      "بررسی می‌کند که آیا نقل‌قول واقعاً توسط شخص یا سازمان ذکرشده بیان شده است یا خیر.",
    attributedTo: "منتسب به",
  },
  claims: {
    title: "بررسی ادعا به ادعا",
    description:
      "هر جمله استخراج‌شده به‌طور جداگانه طبقه‌بندی می‌شود. به نظرات حکم درست یا نادرست داده نمی‌شود.",
    empty: "هیچ جمله مستقلی از این پیام استخراج نشد.",
    evidencePrefix: "شاهد",
  },
  emotion: {
    title: "نشانه‌های لحن احساسی",
    description:
      "فقط لحن موجود در متن را نشان می‌دهد — نه احساس فرستنده و نه حکم حقیقت.",
    empty: "نشانه احساسی شدیدی شناسایی نشد.",
    intensitySuffix: "شدت",
  },
  phrases: {
    title: "عبارات حساس و الگوهای اقناعی",
    description:
      "فقط شاخص‌های ریسک ارتباطی. فوریت یا فشار برای بازنشر به‌طور خودکار نادرستی ادعا را ثابت نمی‌کند.",
    empty: "عبارت اقناعی مشکوک یا الگوی فشار برای بازنشر شناسایی نشد.",
    flaggedHeading: "عبارات علامت‌گذاری‌شده",
    patternsHeading: "الگوهای رفتاری",
  },
  evidence: {
    supports: "پشتیبانی می‌کند",
    contradicts: "رد می‌کند",
    contextual: "زمینه‌ای",
    publishedLabel: "انتشار",
    limitedExtract: "بخش محدود (فقط خلاصه)",
    unknownPublisher: "منبع",
  },
  citations: {
    title: "منابع و ارجاعات",
    description:
      "تمام لینک‌های قابل کلیک زیر مستقیماً در طول این بررسی بازیابی شده‌اند.",
    empty:
      "هیچ منبع خارجی برای این بررسی بازیابی نشد. ادعاهای بدون شواهد معتبر، تأییدنشده علامت‌گذاری می‌شوند.",
  },
  media: {
    modes: {
      text: "بررسی متن",
      image: "بررسی تصویر",
      video: "بررسی ویدیو",
    },
    dropImage: "تصویر را اینجا بکشید و رها کنید یا برای انتخاب کلیک کنید",
    dropVideo: "ویدیو را اینجا بکشید و رها کنید یا برای انتخاب کلیک کنید",
    formatsImage: "JPG, JPEG, PNG, WEBP · حداکثر 15 مگابایت",
    formatsVideo: "MP4, MOV, WEBM · حداکثر 100 مگابایت · 5 دقیقه",
    accompanyingLabel: "پیام یا ادعای همراه (اختیاری)",
    accompanyingPlaceholder:
      "توضیح یا ادعای واتساپ همراه با این تصویر یا ویدیو را اینجا قرار دهید…",
    submitImage: "بررسی تصویر",
    submitVideo: "بررسی ویدیو",
    uploading: "در حال بارگذاری و اعتبارسنجی رسانه…",
    missingFileError: "لطفاً یک فایل برای بررسی انتخاب کنید.",
    removeFile: "حذف",
    processingTitle: "در حال بررسی رسانه…",
    processingDescription:
      "فراداده، اصالت رسانه، محتوای بصری/صوتی، زمینه و ادعاهای واقعی به‌صورت جداگانه ارزیابی می‌شوند.",
    dimensionsHeading: "ارزیابی نهایی چندبعدی",
    dimensions: {
      authenticity: "اصالت رسانه",
      context: "دقت زمینه",
      claims: "دقت ادعاها",
      attribution: "دقت انتساب",
      provenance: "وضعیت منشأ",
    },
    mediaInfoTitle: "اطلاعات رسانه",
    authenticityTitle: "اصالت و منشأ رسانه",
    contextTitle: "راستی‌آزمایی زمینه",
    timelineTitle: "خط زمانی ویدیو",
    ocrTitle: "متن استخراج‌شده از تصویر (OCR)",
    transcriptTitle: "رونویسی گفتار",
    crossModalTitle: "نشانه‌های سازگاری چندوجهی",
    noEarlierMatches: "هیچ انتشار پیشین مطابقی اثبات نشد.",
    limitationsHeading: "محدودیت‌های شناخته‌شده",
    notAssessedNote:
      "در صورت نبود ابزار تشخیص تخصصی، به‌جای امتیاز ساختگی مقدار NOT_ASSESSED نمایش داده می‌شود.",
  },
};
