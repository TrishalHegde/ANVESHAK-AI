"use client";

import React from "react";
import { Languages } from "lucide-react";
import type { ReportLanguage } from "@/lib/types";
import { useI18n } from "@/components/i18n-provider";
import { GlobalLanguageSelector } from "@/components/global-language-selector";

interface LanguageSelectorProps {
  value: ReportLanguage;
  onChange: (lang: ReportLanguage) => void;
  disabled?: boolean;
}

/**
 * Independent Investigation Report Language selector.
 * Kept intentionally separate from Interface Language and auto-detected message language.
 */
export function LanguageSelector({
  value,
  onChange,
  disabled,
}: LanguageSelectorProps) {
  const { t } = useI18n();

  return (
    <div className="flex flex-wrap items-center gap-2">
      <span className="inline-flex items-center gap-1.5 text-xs font-medium text-muted-foreground">
        <Languages className="h-3.5 w-3.5" />
        {t.selector.reportLabel}:
      </span>
      <GlobalLanguageSelector
        mode="report"
        value={value}
        onChange={onChange}
        disabled={disabled}
        compact
      />
    </div>
  );
}
