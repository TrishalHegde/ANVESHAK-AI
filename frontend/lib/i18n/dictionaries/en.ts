import type { TranslationDictionary } from "../types";

export const en: TranslationDictionary = {
  brand: {
    name: "ANVESHAK AI",
    tagline: "Evidence-backed verification",
    footerPrincipal:
      "ANVESHAK AI explains evidence rather than manufacturing certainty.",
    footerSeparation:
      "Linguistic signals are kept separate from factual verdicts.",
  },
  selector: {
    interfaceLabel: "Interface language",
    reportLabel: "Report language",
    searchPlaceholder: "Search language by name or code…",
    popularHeading: "Popular Languages",
    regions: {
      indian: "Indian Languages",
      european: "European Languages",
      international: "Other International Languages",
    },
    noResults: "No matching languages found.",
    currentBadge: "Selected",
    rtlBadge: "RTL",
    translationComplete: "Full UI",
    translationComingSoon: "UI coming soon",
    fallbackNoticeTitle: "Interface translation not yet complete",
    fallbackNoticeBody:
      "is in our global registry, but its full interface translation is still in progress. Interface labels are temporarily shown in English. You can still submit messages and request reports in any language.",
    close: "Close",
    changeLanguage: "Language",
    modelCompatibilityNote:
      "Report quality depends on Groq model support for the selected language. Test non-English languages separately.",
  },
  home: {
    heroLine1: "Understand the message.",
    heroLine2: "Investigate the claim.",
    heroDescription:
      "Paste any forwarded WhatsApp message, quote, or announcement. ANVESHAK AI breaks it down, checks who said it, searches credible sources, and explains the findings simply.",
    pillars: {
      multilingual: {
        title: "Multilingual understanding",
        description:
          "Auto-detects submitted message languages while preserving the original wording verbatim.",
      },
      separation: {
        title: "Facts separate from opinion",
        description:
          "Splits mixed messages into atomic claims, attributions, and opinions so each is evaluated appropriately.",
      },
      evidence: {
        title: "Traceable evidence",
        description:
          "Searches authoritative sources and returns clickable citations — or UNVERIFIED when evidence is insufficient.",
      },
      tone: {
        title: "Tone ≠ truth",
        description:
          "Flags urgency, fear, and forwarding pressure strictly as communication signals, never as proof of falsity.",
      },
    },
  },
  input: {
    label: "Paste forwarded message (any language)",
    placeholder:
      "Example: Paste any WhatsApp forward, news claim, political quote, or government announcement here…",
    submit: "Investigate Message",
    submitting: "Starting investigation…",
    emptyError: "Please paste a WhatsApp or forwarded message to investigate.",
    submitError:
      "Could not start the investigation. Please check if the backend is running.",
    samplesLabel: "Try a sample:",
    samples: {
      en: "English — Gov & Quote",
      kn: "Kannada — Free Laptops",
      hi: "Hindi — Health Claim",
    },
  },
  progress: {
    title: "Investigating message…",
    description:
      "We separate linguistic tone from factual claims, search authoritative sources, and verify every citation.",
    stages: {
      queued: "Queued for investigation",
      interpreting_message: "Understanding language & context",
      analyzing_language_and_tone:
        "Analyzing phrases, tone & persuasion patterns",
      extracting_statements: "Extracting individual statements & claims",
      classifying_statements: "Separating facts, attributions & opinions",
      verifying_attributions: "Checking attribution sources",
      researching_claims: "Searching authoritative evidence",
      extracting_articles: "Reading relevant source passages",
      evaluating_evidence: "Evaluating supporting & contradicting evidence",
      generating_verdict: "Determining evidence-backed verdicts",
      generating_report: "Writing plain-language report & citations",
    },
  },
  report: {
    newInvestigation: "New investigation",
    modelLabel: "Model",
    promptVersionLabel: "Prompt v",
    loadErrorTitle: "Unable to retrieve investigation",
    loadErrorFallback: "Could not load investigation status.",
    returnHome: "Return home",
    failedTitle: "Investigation could not be completed",
    failedFallback:
      "An unexpected error occurred while processing the message.",
    tryAnother: "Try another message",
    originalMessageTitle: "Original Submitted Message",
    linguisticBannerTitle:
      "Linguistic analysis is separate from factual verification.",
    linguisticBannerBody:
      "Emotional tone and persuasive phrasing indicate how a message is written — never whether its claims are true or false.",
  },
  verdict: {
    overallAssessment: "Overall Assessment",
    detectedLabel: "Detected",
    reportLabel: "Report",
    subjectLabel: "Subject",
    recommendationLabel: "Recommendation",
    statuses: {
      TRUE: {
        label: "TRUE",
        subtitle: "Supported by reliable evidence",
      },
      FALSE: {
        label: "FALSE",
        subtitle: "Contradicted by reliable evidence",
      },
      PARTIALLY_TRUE: {
        label: "PARTIALLY TRUE",
        subtitle: "Contains both accurate and inaccurate elements",
      },
      MISLEADING: {
        label: "MISLEADING",
        subtitle: "Missing important context or framing",
      },
      MIXED: {
        label: "MIXED",
        subtitle: "Multiple claims with different verification findings",
      },
      OPINION: {
        label: "OPINION",
        subtitle: "Subjective viewpoint rather than a verifiable fact",
      },
      UNVERIFIED: {
        label: "UNVERIFIED",
        subtitle: "Insufficient reliable evidence to establish accuracy",
      },
    },
  },
  attribution: {
    title: "Attribution Verification",
    description:
      "Checks whether quoted statements were genuinely made by the attributed person or organisation. “Not Verified” does not prove a statement was never made.",
    attributedTo: "Attributed to",
  },
  claims: {
    title: "Claim-by-Claim Breakdown",
    description:
      "Each extracted statement is classified separately. Opinions are never given true/false verdicts.",
    empty: "No individual statements were extracted from this message.",
    evidencePrefix: "Evidence",
  },
  emotion: {
    title: "Emotional Tone Signals",
    description:
      "Reflects tone expressed in the text only — not the sender’s emotions and not a truth verdict.",
    empty: "No strong emotional tone signals detected.",
    intensitySuffix: "intensity",
  },
  phrases: {
    title: "Critical Phrases & Persuasion Patterns",
    description:
      "Communication-risk indicators only. High urgency or forwarding pressure does not automatically prove a claim is false.",
    empty:
      "No suspicious persuasive phrases or forwarding pressure patterns detected.",
    flaggedHeading: "Flagged Phrases",
    patternsHeading: "Behavioural Patterns",
  },
  evidence: {
    supports: "Supports",
    contradicts: "Contradicts",
    contextual: "Contextual",
    publishedLabel: "Published",
    limitedExtract: "Limited extract (snippet only)",
    unknownPublisher: "Source",
  },
  citations: {
    title: "Sources & Citations",
    description:
      "Every clickable source below was retrieved directly during this investigation. No links are fabricated.",
    empty:
      "No external sources were retrieved for this investigation. Claims without reliable external evidence are marked UNVERIFIED.",
  },
  media: {
    modes: {
      text: "Text Investigation",
      image: "Image Investigation",
      video: "Video Investigation",
    },
    dropImage: "Drag & drop an image here, or click to select",
    dropVideo: "Drag & drop a video here, or click to select",
    formatsImage: "JPG, JPEG, PNG, WEBP · Max 15 MB (signature validated)",
    formatsVideo: "MP4, MOV, WEBM · Max 100 MB · Max 5 min (signature validated)",
    accompanyingLabel: "Accompanying message or claim (optional)",
    accompanyingPlaceholder:
      "Paste the WhatsApp caption, description, or claim circulated with this image or video…",
    submitImage: "Investigate Image",
    submitVideo: "Investigate Video",
    uploading: "Uploading & validating media…",
    missingFileError: "Please select a file to investigate.",
    removeFile: "Remove",
    processingTitle: "Investigating media…",
    processingDescription:
      "Evaluating media metadata, provenance, visual/audio content, context accuracy, and factual claims separately.",
    dimensionsHeading: "Final Multidimensional Assessment",
    dimensions: {
      authenticity: "Media Authenticity",
      context: "Context Accuracy",
      claims: "Claim Accuracy",
      attribution: "Attribution Accuracy",
      provenance: "Provenance Status",
    },
    mediaInfoTitle: "Media Information",
    authenticityTitle: "Media Authenticity & Provenance",
    contextTitle: "Context Verification",
    timelineTitle: "Video Timeline",
    ocrTitle: "Extracted Visible Text (OCR)",
    transcriptTitle: "Speech Transcript",
    crossModalTitle: "Cross-Modal Consistency Signals",
    noEarlierMatches: "No earlier matching appearances were established.",
    limitationsHeading: "Known Limitations",
    notAssessedNote:
      "Unavailable specialized detectors return NOT_ASSESSED rather than fabricated scores.",
  },
};
