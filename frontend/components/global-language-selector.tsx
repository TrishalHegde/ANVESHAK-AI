"use client";

import React, { useEffect, useMemo, useRef, useState } from "react";
import { Check, ChevronDown, Globe, Search, Star, X } from "lucide-react";
import {
  LANGUAGE_REGISTRY,
  getLanguageEntry,
  type LanguageEntry,
  type LanguageRegion,
} from "@/lib/i18n";
import { useI18n } from "@/components/i18n-provider";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

interface GlobalLanguageSelectorProps {
  value: string;
  onChange: (code: string) => void;
  mode: "interface" | "report";
  disabled?: boolean;
  compact?: boolean;
}

const REGION_ORDER: LanguageRegion[] = ["indian", "european", "international"];

export function GlobalLanguageSelector({
  value,
  onChange,
  mode,
  disabled,
  compact,
}: GlobalLanguageSelectorProps) {
  const { t } = useI18n();
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const searchRef = useRef<HTMLInputElement>(null);

  const selectedEntry = getLanguageEntry(value);

  useEffect(() => {
    if (!open) {
      setQuery("");
      return;
    }
    const timer = setTimeout(() => searchRef.current?.focus(), 40);
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(false);
    };
    window.addEventListener("keydown", onKeyDown);
    return () => {
      clearTimeout(timer);
      window.removeEventListener("keydown", onKeyDown);
    };
  }, [open]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return LANGUAGE_REGISTRY;
    return LANGUAGE_REGISTRY.filter(
      (l) =>
        l.nativeName.toLowerCase().includes(q) ||
        l.englishName.toLowerCase().includes(q) ||
        l.code.toLowerCase().includes(q)
    );
  }, [query]);

  const popular = useMemo(
    () => (query.trim() ? [] : filtered.filter((l) => l.popular)),
    [filtered, query]
  );

  const groupedByRegion = useMemo(() => {
    return REGION_ORDER.map((region) => ({
      region,
      label: t.selector.regions[region],
      items: filtered.filter((l) => l.region === region),
    })).filter((g) => g.items.length > 0);
  }, [filtered, t]);

  const handleSelect = (code: string) => {
    onChange(code);
    setOpen(false);
  };

  const renderRow = (entry: LanguageEntry) => {
    const isSelected = entry.code === selectedEntry.code;
    const isComplete = entry.translationStatus === "complete";
    return (
      <button
        key={entry.code}
        type="button"
        onClick={() => handleSelect(entry.code)}
        className={cn(
          "flex w-full items-center justify-between gap-2 rounded-lg px-3 py-2 text-start text-sm transition-colors",
          isSelected
            ? "bg-primary/10 text-primary font-medium"
            : "hover:bg-muted text-foreground"
        )}
      >
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2 flex-wrap">
            <span className="font-medium truncate" dir={entry.dir}>
              {entry.nativeName}
            </span>
            {entry.nativeName !== entry.englishName && (
              <span className="text-xs text-muted-foreground truncate">
                {entry.englishName}
              </span>
            )}
            <span className="text-[11px] font-mono uppercase text-muted-foreground/80">
              {entry.code}
            </span>
          </div>
        </div>

        <div className="flex items-center gap-1.5 shrink-0">
          {entry.dir === "rtl" && (
            <Badge variant="info" className="text-[10px] px-1.5 py-0">
              {t.selector.rtlBadge}
            </Badge>
          )}
          {mode === "interface" && (
            <Badge
              variant={isComplete ? "success" : "neutral"}
              className="text-[10px] px-1.5 py-0"
            >
              {isComplete
                ? t.selector.translationComplete
                : t.selector.translationComingSoon}
            </Badge>
          )}
          {isSelected && <Check className="h-4 w-4 text-primary" />}
        </div>
      </button>
    );
  };

  return (
    <>
      <button
        type="button"
        disabled={disabled}
        onClick={() => setOpen(true)}
        aria-haspopup="dialog"
        aria-expanded={open}
        className={cn(
          "inline-flex items-center gap-2 rounded-lg border border-border bg-white px-3 py-1.5 text-xs font-medium text-foreground shadow-sm transition-colors hover:bg-muted/60 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring disabled:opacity-50",
          compact ? "h-9" : "h-10"
        )}
      >
        <Globe className="h-4 w-4 text-primary shrink-0" />
        <span className="truncate max-w-[140px]" dir={selectedEntry.dir}>
          {selectedEntry.nativeName}
        </span>
        {selectedEntry.dir === "rtl" && (
          <Badge variant="info" className="hidden sm:inline-flex text-[10px] px-1.5 py-0">
            {t.selector.rtlBadge}
          </Badge>
        )}
        <ChevronDown className="h-3.5 w-3.5 text-muted-foreground shrink-0" />
      </button>

      {open && (
        <div
          className="fixed inset-0 z-50 flex items-end sm:items-center justify-center bg-slate-900/40 backdrop-blur-[1px] p-0 sm:p-4"
          role="dialog"
          aria-modal="true"
          aria-label={
            mode === "interface"
              ? t.selector.interfaceLabel
              : t.selector.reportLabel
          }
          onClick={() => setOpen(false)}
        >
          <div
            className="flex max-h-[85vh] w-full sm:max-w-lg flex-col rounded-t-2xl sm:rounded-2xl border border-border bg-white shadow-xl overflow-hidden"
            onClick={(e) => e.stopPropagation()}
          >
            {/* Header */}
            <div className="flex items-center justify-between border-b border-border px-4 py-3.5">
              <div>
                <h2 className="text-sm font-semibold text-foreground">
                  {mode === "interface"
                    ? t.selector.interfaceLabel
                    : t.selector.reportLabel}
                </h2>
                <p className="text-[11px] text-muted-foreground">
                  {t.selector.currentBadge}:{" "}
                  <span className="font-medium text-foreground" dir={selectedEntry.dir}>
                    {selectedEntry.nativeName}
                  </span>{" "}
                  ({selectedEntry.englishName})
                </p>
              </div>
              <button
                type="button"
                onClick={() => setOpen(false)}
                aria-label={t.selector.close}
                className="rounded-lg p-1.5 text-muted-foreground hover:bg-muted hover:text-foreground"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            {/* Search */}
            <div className="border-b border-border p-3 bg-slate-50/70">
              <div className="relative">
                <Search className="pointer-events-none absolute start-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
                <input
                  ref={searchRef}
                  type="text"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder={t.selector.searchPlaceholder}
                  className="w-full rounded-lg border border-input bg-white ps-9 pe-3 py-2 text-sm text-foreground placeholder:text-muted-foreground focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
                />
              </div>
              {mode === "report" && (
                <p className="mt-2 text-[11px] text-muted-foreground leading-snug">
                  {t.selector.modelCompatibilityNote}
                </p>
              )}
            </div>

            {/* List */}
            <div className="overflow-y-auto p-3 space-y-4">
              {filtered.length === 0 ? (
                <p className="py-8 text-center text-sm text-muted-foreground">
                  {t.selector.noResults}
                </p>
              ) : (
                <>
                  {popular.length > 0 && (
                    <section className="space-y-1">
                      <h3 className="flex items-center gap-1.5 px-2 text-[11px] font-semibold uppercase tracking-wider text-muted-foreground">
                        <Star className="h-3 w-3 text-amber-500" />
                        {t.selector.popularHeading}
                      </h3>
                      <div className="space-y-0.5">
                        {popular.map((entry) => renderRow(entry))}
                      </div>
                    </section>
                  )}

                  {groupedByRegion.map((group) => (
                    <section key={group.region} className="space-y-1">
                      <h3 className="px-2 text-[11px] font-semibold uppercase tracking-wider text-muted-foreground">
                        {group.label} ({group.items.length})
                      </h3>
                      <div className="space-y-0.5">
                        {group.items.map((entry) => renderRow(entry))}
                      </div>
                    </section>
                  ))}
                </>
              )}
            </div>
          </div>
        </div>
      )}
    </>
  );
}
