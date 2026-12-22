"use client";

import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";
import {
  DEFAULT_LANGUAGE_CODE,
  getDictionary,
  getLanguageEntry,
  type LanguageEntry,
  type TextDirection,
  type TranslationDictionary,
} from "@/lib/i18n";

const STORAGE_KEY = "anveshak_ui_language";

interface I18nContextValue {
  uiLanguage: string;
  setUiLanguage: (code: string) => void;
  languageMeta: LanguageEntry;
  dir: TextDirection;
  isRtl: boolean;
  isFallbackToEnglish: boolean;
  t: TranslationDictionary;
}

const I18nContext = createContext<I18nContextValue | null>(null);

export function I18nProvider({ children }: { children: React.ReactNode }) {
  const [uiLanguage, setUiLanguageState] = useState<string>(DEFAULT_LANGUAGE_CODE);
  const [hydrated, setHydrated] = useState(false);

  useEffect(() => {
    try {
      const saved = window.localStorage.getItem(STORAGE_KEY);
      if (saved) {
        setUiLanguageState(saved.toLowerCase().trim());
      }
    } catch {
      // ignore storage errors
    } finally {
      setHydrated(true);
    }
  }, []);

  const setUiLanguage = useCallback((code: string) => {
    const normalized = code.toLowerCase().trim() || DEFAULT_LANGUAGE_CODE;
    setUiLanguageState(normalized);
    try {
      window.localStorage.setItem(STORAGE_KEY, normalized);
    } catch {
      // ignore storage errors
    }
  }, []);

  const value = useMemo<I18nContextValue>(() => {
    const languageMeta = getLanguageEntry(uiLanguage);
    const { dictionary, isFallback } = getDictionary(uiLanguage);
    return {
      uiLanguage,
      setUiLanguage,
      languageMeta,
      dir: languageMeta.dir,
      isRtl: languageMeta.dir === "rtl",
      isFallbackToEnglish: isFallback,
      t: dictionary,
    };
  }, [uiLanguage, setUiLanguage]);

  useEffect(() => {
    if (!hydrated) return;
    document.documentElement.lang = value.languageMeta.code;
    document.documentElement.dir = value.dir;
  }, [hydrated, value.languageMeta.code, value.dir]);

  return (
    <I18nContext.Provider value={value}>
      <div dir={value.dir} className="min-h-screen flex flex-col">
        {children}
      </div>
    </I18nContext.Provider>
  );
}

export function useI18n(): I18nContextValue {
  const ctx = useContext(I18nContext);
  if (!ctx) {
    throw new Error("useI18n must be used within an I18nProvider.");
  }
  return ctx;
}
