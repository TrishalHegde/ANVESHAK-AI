"use client";

import React from "react";
import Link from "next/link";
import { AlertTriangle, ShieldCheck } from "lucide-react";
import { useI18n } from "@/components/i18n-provider";
import { GlobalLanguageSelector } from "@/components/global-language-selector";

export function AppShell({ children }: { children: React.ReactNode }) {
  const { t, uiLanguage, setUiLanguage, languageMeta, isFallbackToEnglish } =
    useI18n();

  return (
    <>
      <header className="sticky top-0 z-30 border-b border-border/80 bg-white/95 backdrop-blur">
        <div className="mx-auto flex h-16 max-w-5xl items-center justify-between gap-3 px-4 sm:px-6">
          <Link href="/" className="flex items-center gap-2.5 group min-w-0">
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-primary text-white shadow-sm">
              <ShieldCheck className="h-5 w-5" />
            </div>
            <div className="leading-tight min-w-0">
              <span className="block text-base font-bold tracking-tight text-slate-900 truncate">
                {t.brand.name}
              </span>
              <span className="hidden sm:block text-[11px] font-medium text-muted-foreground truncate">
                {t.brand.tagline}
              </span>
            </div>
          </Link>

          <GlobalLanguageSelector
            mode="interface"
            value={uiLanguage}
            onChange={setUiLanguage}
            compact
          />
        </div>
      </header>

      {isFallbackToEnglish && (
        <div className="border-b border-amber-200 bg-amber-50">
          <div className="mx-auto flex max-w-5xl items-start gap-2.5 px-4 py-2.5 text-xs text-amber-900 sm:px-6">
            <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-700" />
            <p>
              <strong>{t.selector.fallbackNoticeTitle}:</strong>{" "}
              <span dir={languageMeta.dir} className="font-semibold">
                {languageMeta.nativeName}
              </span>{" "}
              ({languageMeta.englishName}) {t.selector.fallbackNoticeBody}
            </p>
          </div>
        </div>
      )}

      <main className="flex-1">{children}</main>

      <footer className="border-t border-border/70 bg-white py-6">
        <div className="mx-auto max-w-5xl px-4 sm:px-6 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs text-muted-foreground">
          <p>{t.brand.footerPrincipal}</p>
          <p>{t.brand.footerSeparation}</p>
        </div>
      </footer>
    </>
  );
}
