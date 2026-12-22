import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";
import { getLanguageEntry } from "@/lib/i18n/registry";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatLabel(value?: string | null): string {
  if (!value) return "";
  return value
    .replace(/_/g, " ")
    .toLowerCase()
    .replace(/\b\w/g, (c) => c.toUpperCase());
}

export function languageDisplayName(code?: string | null): string {
  if (!code) return "Auto";
  const entry = getLanguageEntry(code);
  if (entry.nativeName === entry.englishName) {
    return entry.englishName;
  }
  return `${entry.nativeName} (${entry.englishName})`;
}
