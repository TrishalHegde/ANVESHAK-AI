export interface TranslationDictionary {
  brand: {
    name: string;
    tagline: string;
    footerPrincipal: string;
    footerSeparation: string;
  };
  selector: {
    interfaceLabel: string;
    reportLabel: string;
    searchPlaceholder: string;
    popularHeading: string;
    regions: {
      indian: string;
      european: string;
      international: string;
    };
    noResults: string;
    currentBadge: string;
    rtlBadge: string;
    translationComplete: string;
    translationComingSoon: string;
    fallbackNoticeTitle: string;
    fallbackNoticeBody: string;
    close: string;
    changeLanguage: string;
    modelCompatibilityNote: string;
  };
  home: {
    heroLine1: string;
    heroLine2: string;
    heroDescription: string;
    pillars: {
      multilingual: { title: string; description: string };
      separation: { title: string; description: string };
      evidence: { title: string; description: string };
      tone: { title: string; description: string };
    };
  };
  input: {
    label: string;
    placeholder: string;
    submit: string;
    submitting: string;
    emptyError: string;
    submitError: string;
    samplesLabel: string;
    samples: {
      en: string;
      kn: string;
      hi: string;
    };
  };
  progress: {
    title: string;
    description: string;
    stages: {
      queued: string;
      interpreting_message: string;
      analyzing_language_and_tone: string;
      extracting_statements: string;
      classifying_statements: string;
      verifying_attributions: string;
      researching_claims: string;
      extracting_articles: string;
      evaluating_evidence: string;
      generating_verdict: string;
      generating_report: string;
    };
  };
  report: {
    newInvestigation: string;
    modelLabel: string;
    promptVersionLabel: string;
    loadErrorTitle: string;
    loadErrorFallback: string;
    returnHome: string;
    failedTitle: string;
    failedFallback: string;
    tryAnother: string;
    originalMessageTitle: string;
    linguisticBannerTitle: string;
    linguisticBannerBody: string;
  };
  verdict: {
    overallAssessment: string;
    detectedLabel: string;
    reportLabel: string;
    subjectLabel: string;
    recommendationLabel: string;
    statuses: {
      TRUE: { label: string; subtitle: string };
      FALSE: { label: string; subtitle: string };
      PARTIALLY_TRUE: { label: string; subtitle: string };
      MISLEADING: { label: string; subtitle: string };
      MIXED: { label: string; subtitle: string };
      OPINION: { label: string; subtitle: string };
      UNVERIFIED: { label: string; subtitle: string };
    };
  };
  attribution: {
    title: string;
    description: string;
    attributedTo: string;
  };
  claims: {
    title: string;
    description: string;
    empty: string;
    evidencePrefix: string;
  };
  emotion: {
    title: string;
    description: string;
    empty: string;
    intensitySuffix: string;
  };
  phrases: {
    title: string;
    description: string;
    empty: string;
    flaggedHeading: string;
    patternsHeading: string;
  };
  evidence: {
    supports: string;
    contradicts: string;
    contextual: string;
    publishedLabel: string;
    limitedExtract: string;
    unknownPublisher: string;
  };
  citations: {
    title: string;
    description: string;
    empty: string;
  };
  media: {
    modes: {
      text: string;
      image: string;
      video: string;
    };
    dropImage: string;
    dropVideo: string;
    formatsImage: string;
    formatsVideo: string;
    accompanyingLabel: string;
    accompanyingPlaceholder: string;
    submitImage: string;
    submitVideo: string;
    uploading: string;
    missingFileError: string;
    removeFile: string;
    processingTitle: string;
    processingDescription: string;
    dimensionsHeading: string;
    dimensions: {
      authenticity: string;
      context: string;
      claims: string;
      attribution: string;
      provenance: string;
    };
    mediaInfoTitle: string;
    authenticityTitle: string;
    contextTitle: string;
    timelineTitle: string;
    ocrTitle: string;
    transcriptTitle: string;
    crossModalTitle: string;
    noEarlierMatches: string;
    limitationsHeading: string;
    notAssessedNote: string;
  };
}
