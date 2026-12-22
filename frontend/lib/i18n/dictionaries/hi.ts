import type { TranslationDictionary } from "../types";

export const hi: TranslationDictionary = {
  brand: {
    name: "ANVESHAK AI",
    tagline: "साक्ष्य-आधारित सत्यापन",
    footerPrincipal:
      "ANVESHAK AI निश्चितता गढ़ने के बजाय साक्ष्य की व्याख्या करता है।",
    footerSeparation:
      "भाषाई संकेतों को तथ्यात्मक निर्णयों से अलग रखा जाता है।",
  },
  selector: {
    interfaceLabel: "इंटरफ़ेस भाषा",
    reportLabel: "रिपोर्ट भाषा",
    searchPlaceholder: "नाम या कोड से भाषा खोजें…",
    popularHeading: "लोकप्रिय भाषाएँ",
    regions: {
      indian: "भारतीय भाषाएँ",
      european: "यूरोपीय भाषाएँ",
      international: "अन्य अंतर्राष्ट्रीय भाषाएँ",
    },
    noResults: "कोई मेल खाने वाली भाषा नहीं मिली।",
    currentBadge: "चयनित",
    rtlBadge: "RTL",
    translationComplete: "पूर्ण UI",
    translationComingSoon: "जल्द आ रहा है",
    fallbackNoticeTitle: "इंटरफ़ेस अनुवाद अभी पूर्ण नहीं है",
    fallbackNoticeBody:
      "हमारी वैश्विक सूची में है, लेकिन इसका पूर्ण इंटरफ़ेस अनुवाद अभी प्रगति पर है। इंटरफ़ेस लेबल अस्थायी रूप से अंग्रेज़ी में दिखाए जा रहे हैं। आप अभी भी किसी भी भाषा में संदेश भेज सकते हैं और रिपोर्ट का अनुरोध कर सकते हैं।",
    close: "बंद करें",
    changeLanguage: "भाषा",
    modelCompatibilityNote:
      "रिपोर्ट की गुणवत्ता चुनी गई भाषा के लिए Groq मॉडल के समर्थन पर निर्भर करती है।",
  },
  home: {
    heroLine1: "संदेश को समझें।",
    heroLine2: "दावे की जाँच करें।",
    heroDescription:
      "कोई भी फ़ॉरवर्ड किया गया WhatsApp संदेश, उद्धरण या घोषणा पेस्ट करें। ANVESHAK AI इसका विश्लेषण करता है, स्रोत की जाँच करता है और सरल भाषा में निष्कर्ष समझाता है।",
    pillars: {
      multilingual: {
        title: "बहुभाषी समझ",
        description:
          "मूल शब्दों को सुरक्षित रखते हुए भेजे गए संदेश की भाषा की स्वतः पहचान करता है।",
      },
      separation: {
        title: "तथ्य और राय अलग",
        description:
          "मिश्रित संदेशों को तथ्यात्मक दावों, उद्धरणों और राय में विभाजित करता है।",
      },
      evidence: {
        title: "विश्वसनीय साक्ष्य",
        description:
          "प्रामाणिक स्रोतों की खोज कर क्लिक करने योग्य संदर्भ देता है — पर्याप्त साक्ष्य न होने पर असत्यापित (UNVERIFIED) बताता है।",
      },
      tone: {
        title: "लहज़ा ≠ सच्चाई",
        description:
          "जल्दबाज़ी, डर और फ़ॉरवर्ड दबाव को केवल संचार संकेत मानता है, झूठ का प्रमाण नहीं।",
      },
    },
  },
  input: {
    label: "फ़ॉरवर्ड किया गया संदेश पेस्ट करें (किसी भी भाषा में)",
    placeholder:
      "उदाहरण: कोई भी WhatsApp संदेश, समाचार दावा, राजनीतिक बयान या सरकारी घोषणा यहाँ पेस्ट करें…",
    submit: "संदेश की जाँच करें",
    submitting: "जाँच शुरू हो रही है…",
    emptyError: "कृपया जाँच के लिए कोई WhatsApp या फ़ॉरवर्ड संदेश पेस्ट करें।",
    submitError:
      "जाँच शुरू नहीं की जा सकी। कृपया जाँचें कि बैकएंड चल रहा है।",
    samplesLabel: "नमूना आज़माएँ:",
    samples: {
      en: "अंग्रेज़ी — सरकारी दावा",
      kn: "कन्नड़ — मुफ़्त लैपटॉप",
      hi: "हिन्दी — स्वास्थ्य दावा",
    },
  },
  progress: {
    title: "संदेश की जाँच चल रही है…",
    description:
      "हम भाषाई लहज़े को तथ्यात्मक दावों से अलग कर प्रामाणिक स्रोतों की जाँच कर रहे हैं।",
    stages: {
      queued: "जाँच कतार में है",
      interpreting_message: "भाषा और संदर्भ समझ रहे हैं",
      analyzing_language_and_tone: "वाक्यांश, भावना और प्रभाव पैटर्न का विश्लेषण",
      extracting_statements: "व्यक्तिगत कथन और दावे निकाले जा रहे हैं",
      classifying_statements: "तथ्य, उद्धरण और राय अलग किए जा रहे हैं",
      verifying_attributions: "उद्धरण स्रोतों की जाँच",
      researching_claims: "प्रामाणिक साक्ष्य खोजे जा रहे हैं",
      extracting_articles: "संबंधित लेखों के अंश पढ़े जा रहे हैं",
      evaluating_evidence: "समर्थक और विरोधी साक्ष्यों का मूल्यांकन",
      generating_verdict: "साक्ष्य-आधारित निष्कर्ष तय किए जा रहे हैं",
      generating_report: "सरल भाषा में रिपोर्ट और संदर्भ तैयार हो रहे हैं",
    },
  },
  report: {
    newInvestigation: "नई जाँच",
    modelLabel: "मॉडल",
    promptVersionLabel: "प्रॉम्प्ट v",
    loadErrorTitle: "जाँच रिपोर्ट प्राप्त नहीं हो सकी",
    loadErrorFallback: "जाँच स्थिति लोड नहीं हो सकी।",
    returnHome: "होम पर लौटें",
    failedTitle: "जाँच पूरी नहीं हो सकी",
    failedFallback: "संदेश संसाधित करते समय एक अप्रत्याशित त्रुटि हुई।",
    tryAnother: "दूसरा संदेश आज़माएँ",
    originalMessageTitle: "मूल प्रस्तुत संदेश",
    linguisticBannerTitle:
      "भाषाई विश्लेषण तथ्यात्मक सत्यापन से अलग है।",
    linguisticBannerBody:
      "भावनात्मक लहज़ा और प्रेरक भाषा केवल लिखने के तरीके को दर्शाते हैं — यह नहीं कि दावा सच है या झूठ।",
  },
  verdict: {
    overallAssessment: "समग्र आकलन",
    detectedLabel: "पहचानी गई भाषा",
    reportLabel: "रिपोर्ट",
    subjectLabel: "विषय",
    recommendationLabel: "सिफ़ारिश",
    statuses: {
      TRUE: { label: "सत्य", subtitle: "विश्वसनीय साक्ष्यों से समर्थित" },
      FALSE: { label: "असत्य", subtitle: "विश्वसनीय साक्ष्यों से खंडित" },
      PARTIALLY_TRUE: {
        label: "आंशिक रूप से सत्य",
        subtitle: "इसमें सही और गलत दोनों तत्व हैं",
      },
      MISLEADING: {
        label: "भ्रामक",
        subtitle: "महत्वपूर्ण संदर्भ या जानकारी अधूरी है",
      },
      MIXED: {
        label: "मिश्रित",
        subtitle: "विभिन्न दावों के अलग-अलग निष्कर्ष हैं",
      },
      OPINION: {
        label: "राय",
        subtitle: "यह तथ्यात्मक दावे के बजाय व्यक्तिगत दृष्टिकोण है",
      },
      UNVERIFIED: {
        label: "असत्यापित",
        subtitle: "सटीकता सिद्ध करने के लिए पर्याप्त साक्ष्य नहीं हैं",
      },
    },
  },
  attribution: {
    title: "उद्धरण सत्यापन",
    description:
      "जाँचता है कि उद्धृत बयान वास्तव में उसी व्यक्ति या संस्था द्वारा दिया गया था या नहीं। “असत्यापित” का अर्थ यह नहीं है कि बयान कभी नहीं दिया गया।",
    attributedTo: "कथित वक्ता / संस्था",
  },
  claims: {
    title: "दावा-दर-दावा विश्लेषण",
    description:
      "प्रत्येक कथन को अलग-अलग वर्गीकृत किया जाता है। राय को सत्य/असत्य निर्णय नहीं दिया जाता।",
    empty: "इस संदेश से कोई अलग कथन नहीं निकाला गया।",
    evidencePrefix: "साक्ष्य",
  },
  emotion: {
    title: "भावनात्मक लहज़े के संकेत",
    description:
      "केवल पाठ में व्यक्त लहज़े को दर्शाता है — भेजने वाले की भावना या सच्चाई का निर्णय नहीं।",
    empty: "कोई तीव्र भावनात्मक संकेत नहीं मिला।",
    intensitySuffix: "तीव्रता",
  },
  phrases: {
    title: "संवेदनशील वाक्यांश और प्रभाव पैटर्न",
    description:
      "केवल संचार-जोखिम संकेतक। जल्दबाज़ी या फ़ॉरवर्ड दबाव किसी दावे को अपने आप झूठा साबित नहीं करता।",
    empty: "कोई संदिग्ध प्रेरक वाक्यांश या दबाव पैटर्न नहीं मिला।",
    flaggedHeading: "चिह्नित वाक्यांश",
    patternsHeading: "व्यावहारिक पैटर्न",
  },
  evidence: {
    supports: "समर्थन करता है",
    contradicts: "खंडन करता है",
    contextual: "संदर्भात्मक",
    publishedLabel: "प्रकाशन तिथि",
    limitedExtract: "सीमित अंश (केवल स्निपेट)",
    unknownPublisher: "स्रोत",
  },
  citations: {
    title: "स्रोत और संदर्भ",
    description:
      "नीचे दिया गया प्रत्येक क्लिक करने योग्य स्रोत सीधे इस जाँच के दौरान प्राप्त किया गया है।",
    empty:
      "इस जाँच के लिए कोई बाहरी स्रोत प्राप्त नहीं हुआ। बिना विश्वसनीय साक्ष्य वाले दावों को असत्यापित चिह्नित किया जाता है।",
  },
  media: {
    modes: {
      text: "टेक्स्ट जाँच",
      image: "छवि जाँच",
      video: "वीडियो जाँच",
    },
    dropImage: "छवि यहाँ खींचें और छोड़ें, या चुनने के लिए क्लिक करें",
    dropVideo: "वीडियो यहाँ खींचें और छोड़ें, या चुनने के लिए क्लिक करें",
    formatsImage: "JPG, JPEG, PNG, WEBP · अधिकतम 15 MB",
    formatsVideo: "MP4, MOV, WEBM · अधिकतम 100 MB · अधिकतम 5 मिनट",
    accompanyingLabel: "साथ में भेजा गया संदेश या दावा (वैकल्पिक)",
    accompanyingPlaceholder:
      "इस छवि या वीडियो के साथ साझा किया गया WhatsApp संदेश या दावा पेस्ट करें…",
    submitImage: "छवि की जाँच करें",
    submitVideo: "वीडियो की जाँच करें",
    uploading: "मीडिया अपलोड और सत्यापित हो रहा है…",
    missingFileError: "कृपया जाँच के लिए एक फ़ाइल चुनें।",
    removeFile: "हटाएँ",
    processingTitle: "मीडिया की जाँच चल रही है…",
    processingDescription:
      "मीडिया मेटाडेटा, प्रामाणिकता, दृश्य/ऑडियो सामग्री, संदर्भ और तथ्यात्मक दावों का अलग-अलग मूल्यांकन हो रहा है।",
    dimensionsHeading: "अंतिम बहुआयामी आकलन",
    dimensions: {
      authenticity: "मीडिया प्रामाणिकता",
      context: "संदर्भ सटीकता",
      claims: "दावा सटीकता",
      attribution: "उद्धरण सटीकता",
      provenance: "उद्गम स्थिति",
    },
    mediaInfoTitle: "मीडिया जानकारी",
    authenticityTitle: "मीडिया प्रामाणिकता और उद्गम",
    contextTitle: "संदर्भ सत्यापन",
    timelineTitle: "वीडियो टाइमलाइन",
    ocrTitle: "निकाला गया दृश्य पाठ (OCR)",
    transcriptTitle: "वाणी प्रतिलेख",
    crossModalTitle: "क्रॉस-मॉडल संगति संकेत",
    noEarlierMatches: "कोई पूर्व मिलान स्रोत स्थापित नहीं हुआ।",
    limitationsHeading: "ज्ञात सीमाएँ",
    notAssessedNote:
      "विशेष डिटेक्टर अनुपलब्ध होने पर काल्पनिक स्कोर के बजाय NOT_ASSESSED दिखाया जाता है।",
  },
};
