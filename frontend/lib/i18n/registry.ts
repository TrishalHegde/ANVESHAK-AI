export type LanguageRegion = "indian" | "european" | "international";
export type TextDirection = "ltr" | "rtl";
export type TranslationStatus = "complete" | "coming_soon";

export interface LanguageEntry {
  code: string;
  nativeName: string;
  englishName: string;
  region: LanguageRegion;
  dir: TextDirection;
  popular: boolean;
  translationStatus: TranslationStatus;
}

/**
 * Central Language Registry for ANVESHAK AI (37 languages).
 *
 * IMPORTANT:
 * - Adding a language here does NOT imply its UI translation is complete.
 * - Only languages explicitly marked `translationStatus: "complete"` have full
 *   dictionaries under `lib/i18n/dictionaries/`.
 * - Languages marked `"coming_soon"` clearly disclose incomplete UI coverage
 *   and fall back safely to English for interface labels while preserving
 *   independent input-message and report-language handling.
 */
export const LANGUAGE_REGISTRY: readonly LanguageEntry[] = [
  // ---- Indian (12) ----
  { code: "en", nativeName: "English", englishName: "English", region: "indian", dir: "ltr", popular: true, translationStatus: "complete" },
  { code: "hi", nativeName: "हिन्दी", englishName: "Hindi", region: "indian", dir: "ltr", popular: true, translationStatus: "complete" },
  { code: "kn", nativeName: "ಕನ್ನಡ", englishName: "Kannada", region: "indian", dir: "ltr", popular: true, translationStatus: "complete" },
  { code: "ta", nativeName: "தமிழ்", englishName: "Tamil", region: "indian", dir: "ltr", popular: true, translationStatus: "coming_soon" },
  { code: "te", nativeName: "తెలుగు", englishName: "Telugu", region: "indian", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "ml", nativeName: "മലയാളം", englishName: "Malayalam", region: "indian", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "mr", nativeName: "मराठी", englishName: "Marathi", region: "indian", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "bn", nativeName: "বাংলা", englishName: "Bengali", region: "indian", dir: "ltr", popular: true, translationStatus: "coming_soon" },
  { code: "gu", nativeName: "ગુજરાતી", englishName: "Gujarati", region: "indian", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "pa", nativeName: "ਪੰਜਾਬੀ", englishName: "Punjabi", region: "indian", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "ur", nativeName: "اردو", englishName: "Urdu", region: "indian", dir: "rtl", popular: true, translationStatus: "complete" },
  { code: "or", nativeName: "ଓଡ଼ିଆ", englishName: "Odia", region: "indian", dir: "ltr", popular: false, translationStatus: "coming_soon" },

  // ---- European (14) ----
  { code: "fr", nativeName: "Français", englishName: "French", region: "european", dir: "ltr", popular: true, translationStatus: "coming_soon" },
  { code: "de", nativeName: "Deutsch", englishName: "German", region: "european", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "es", nativeName: "Español", englishName: "Spanish", region: "european", dir: "ltr", popular: true, translationStatus: "coming_soon" },
  { code: "pt", nativeName: "Português", englishName: "Portuguese", region: "european", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "it", nativeName: "Italiano", englishName: "Italian", region: "european", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "nl", nativeName: "Nederlands", englishName: "Dutch", region: "european", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "ru", nativeName: "Русский", englishName: "Russian", region: "european", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "uk", nativeName: "Українська", englishName: "Ukrainian", region: "european", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "pl", nativeName: "Polski", englishName: "Polish", region: "european", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "el", nativeName: "Ελληνικά", englishName: "Greek", region: "european", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "sv", nativeName: "Svenska", englishName: "Swedish", region: "european", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "no", nativeName: "Norsk", englishName: "Norwegian", region: "european", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "da", nativeName: "Dansk", englishName: "Danish", region: "european", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "fi", nativeName: "Suomi", englishName: "Finnish", region: "european", dir: "ltr", popular: false, translationStatus: "coming_soon" },

  // ---- Other International (11) ----
  { code: "ar", nativeName: "العربية", englishName: "Arabic", region: "international", dir: "rtl", popular: true, translationStatus: "complete" },
  { code: "zh", nativeName: "中文", englishName: "Chinese", region: "international", dir: "ltr", popular: true, translationStatus: "coming_soon" },
  { code: "ja", nativeName: "日本語", englishName: "Japanese", region: "international", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "ko", nativeName: "한국어", englishName: "Korean", region: "international", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "tr", nativeName: "Türkçe", englishName: "Turkish", region: "international", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "id", nativeName: "Bahasa Indonesia", englishName: "Indonesian", region: "international", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "ms", nativeName: "Bahasa Melayu", englishName: "Malay", region: "international", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "th", nativeName: "ไทย", englishName: "Thai", region: "international", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "vi", nativeName: "Tiếng Việt", englishName: "Vietnamese", region: "international", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "sw", nativeName: "Kiswahili", englishName: "Swahili", region: "international", dir: "ltr", popular: false, translationStatus: "coming_soon" },
  { code: "fa", nativeName: "فارسی", englishName: "Persian", region: "international", dir: "rtl", popular: false, translationStatus: "complete" },
] as const;

export const DEFAULT_LANGUAGE_CODE = "en";

export const LANGUAGE_BY_CODE: Record<string, LanguageEntry> = Object.fromEntries(
  LANGUAGE_REGISTRY.map((entry) => [entry.code, entry])
);

export const RTL_LANGUAGE_CODES = new Set(
  LANGUAGE_REGISTRY.filter((l) => l.dir === "rtl").map((l) => l.code)
);

export function getLanguageEntry(code?: string | null): LanguageEntry {
  if (!code) return LANGUAGE_BY_CODE[DEFAULT_LANGUAGE_CODE];
  const normalized = code.toLowerCase().trim();
  return LANGUAGE_BY_CODE[normalized] ?? {
    code: normalized,
    nativeName: normalized.toUpperCase(),
    englishName: normalized.toUpperCase(),
    region: "international",
    dir: "ltr",
    popular: false,
    translationStatus: "coming_soon",
  };
}

export function isRtlLanguage(code?: string | null): boolean {
  if (!code) return false;
  return RTL_LANGUAGE_CODES.has(code.toLowerCase().trim());
}

export function getLanguagesByRegion(region: LanguageRegion): LanguageEntry[] {
  return LANGUAGE_REGISTRY.filter((entry) => entry.region === region);
}

export function getPopularLanguages(): LanguageEntry[] {
  return LANGUAGE_REGISTRY.filter((entry) => entry.popular);
}
