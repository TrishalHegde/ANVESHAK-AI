import type { TranslationDictionary } from "./types";
import { DEFAULT_LANGUAGE_CODE } from "./registry";
import { en } from "./dictionaries/en";
import { hi } from "./dictionaries/hi";
import { kn } from "./dictionaries/kn";
import { ar } from "./dictionaries/ar";
import { ur } from "./dictionaries/ur";
import { fa } from "./dictionaries/fa";

export const COMPLETE_DICTIONARIES: Record<string, TranslationDictionary> = {
  en,
  hi,
  kn,
  ar,
  ur,
  fa,
};

export function hasCompleteTranslation(code: string): boolean {
  return code in COMPLETE_DICTIONARIES;
}

export function getDictionary(code: string): {
  dictionary: TranslationDictionary;
  isFallback: boolean;
} {
  const normalized = (code || DEFAULT_LANGUAGE_CODE).toLowerCase().trim();
  const dict = COMPLETE_DICTIONARIES[normalized];
  if (dict) {
    return { dictionary: dict, isFallback: false };
  }
  return { dictionary: en, isFallback: true };
}

export * from "./registry";
export * from "./types";
