"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { AlertCircle, ArrowRight, Briefcase, Loader2, Sparkles } from "lucide-react";
import { createInvestigation } from "@/lib/api";
import type { ReportLanguage } from "@/lib/types";
import { useI18n } from "@/components/i18n-provider";
import { LanguageSelector } from "@/components/language-selector";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { formatLabel } from "@/lib/utils";

const ROLE_CATEGORIES: Record<string, string[]> = {
  general: [
    "suspicious_message",
    "viral_news",
    "social_media_claim",
    "image_context",
    "video_context",
    "government_announcement",
    "online_scam",
    "investment_fraud",
  ],
  banking: [
    "phishing_message",
    "fake_bank_communication",
    "fake_rbi_circular",
    "fake_kyc_notice",
    "payment_screenshot",
    "suspicious_transaction_instruction",
    "investment_scam",
    "financial_document",
    "bank_impersonation",
  ],
  ca: [
    "gst_notice",
    "gst_invoice",
    "income_tax_notice",
    "tax_circular",
    "financial_statement",
    "bank_statement",
    "suspicious_invoice",
    "accounting_claim",
  ],
  healthcare: [
    "medical_claim",
    "drug_claim",
    "vaccine_claim",
    "disease_claim",
    "medical_advisory",
    "clinical_research",
    "medical_document",
    "treatment_claim",
  ],
  journalism: [
    "news_verification",
    "quote_verification",
    "image_context",
    "video_context",
    "deepfake_investigation",
    "source_verification",
    "headline_verification",
    "media_provenance",
  ],
  government: [
    "government_circular",
    "welfare_scheme",
    "recruitment_notice",
    "examination_notification",
    "public_advisory",
    "official_impersonation",
    "government_document",
  ],
};

const ROLE_LABELS: { id: string; label: string }[] = [
  { id: "general", label: "General Public" },
  { id: "banking", label: "Banking & Financial" },
  { id: "ca", label: "CA & Accounting" },
  { id: "healthcare", label: "Healthcare" },
  { id: "journalism", label: "Journalism & Media" },
  { id: "government", label: "Government Services" },
];

const MAX_LENGTH = 5000;

export function MessageInput() {
  const router = useRouter();
  const { t } = useI18n();
  const [message, setMessage] = useState("");
  const [role, setRole] = useState("general");
  const [category, setCategory] = useState(ROLE_CATEGORIES.general[0]);
  // Report language is independent of UI language and role.
  const [reportLanguage, setReportLanguage] = useState<ReportLanguage>("en");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleRoleChange = (nextRole: string) => {
    setRole(nextRole);
    const cats = ROLE_CATEGORIES[nextRole] || ROLE_CATEGORIES.general;
    setCategory(cats[0]);
  };

  const samples: { key: "en" | "kn" | "hi"; label: string; lang: ReportLanguage; text: string }[] = [
    {
      key: "en",
      label: t.input.samples.en,
      lang: "en",
      text: "URGENT!! 100% confirmed!! The Reserve Bank of India has announced that Rs. 2000 notes will be completely invalidated tomorrow midnight. Forward this immediately to everyone you know before it's too late!",
    },
    {
      key: "kn",
      label: t.input.samples.kn,
      lang: "kn",
      text: "ತುರ್ತು ಸುದ್ದಿ! ಸರ್ಕಾರವು ಎಲ್ಲಾ ವಿದ್ಯಾರ್ಥಿಗಳಿಗೆ ಉಚಿತ ಲ್ಯಾಪ್‌ಟಾಪ್ ನೀಡುವುದಾಗಿ ರಹಸ್ಯವಾಗಿ ಘೋಷಿಸಿದೆ. ಇದನ್ನು ತಕ್ಷಣವೇ ನಿಮ್ಮ ಎಲ್ಲಾ ಗುಂಪುಗಳಿಗೆ ಫಾರ್ವರ್ಡ್ ಮಾಡಿ.",
    },
    {
      key: "hi",
      label: t.input.samples.hi,
      lang: "hi",
      text: "100% पक्की खबर! WHO ने कहा है कि सुबह गर्म पानी में नींबू पीने से सभी वायरल बीमारियाँ 24 घंटे में ठीक हो जाती हैं। मीडिया यह कभी नहीं दिखाएगा, सबको शेयर करें!",
    },
  ];

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = message.trim();
    if (!trimmed) {
      setError(t.input.emptyError);
      return;
    }
    setError(null);
    setIsSubmitting(true);
    try {
      const res = await createInvestigation(trimmed, reportLanguage, role, category);
      router.push(`/investigation/${res.investigation_id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : t.input.submitError);
      setIsSubmitting(false);
    }
  };

  const activeCategories = ROLE_CATEGORIES[role] || ROLE_CATEGORIES.general;

  return (
    <Card className="border-slate-200/90 shadow-md">
      <CardContent className="p-5 sm:p-6">
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid gap-3 sm:grid-cols-2">
            <div className="space-y-1">
              <label
                htmlFor="investigation-role"
                className="inline-flex items-center gap-1.5 text-xs font-medium text-muted-foreground"
              >
                <Briefcase className="h-3.5 w-3.5" />
                Role
              </label>
              <select
                id="investigation-role"
                value={role}
                disabled={isSubmitting}
                onChange={(e) => handleRoleChange(e.target.value)}
                className="h-10 w-full rounded-lg border border-input bg-white px-3 text-sm text-foreground focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
              >
                {ROLE_LABELS.map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.label}
                  </option>
                ))}
              </select>
            </div>

            <div className="space-y-1">
              <label
                htmlFor="investigation-category"
                className="block text-xs font-medium text-muted-foreground"
              >
                Category
              </label>
              <select
                id="investigation-category"
                value={category}
                disabled={isSubmitting}
                onChange={(e) => setCategory(e.target.value)}
                className="h-10 w-full rounded-lg border border-input bg-white px-3 text-sm text-foreground focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
              >
                {activeCategories.map((c) => (
                  <option key={c} value={c}>
                    {formatLabel(c)}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="space-y-2">
            <label
              htmlFor="whatsapp-message"
              className="flex items-center justify-between gap-2 text-sm font-medium text-foreground"
            >
              <span>{t.input.label}</span>
              <span className="text-xs font-normal text-muted-foreground tabular-nums" dir="ltr">
                {message.length} / {MAX_LENGTH}
              </span>
            </label>
            <textarea
              id="whatsapp-message"
              dir="auto"
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              maxLength={MAX_LENGTH}
              disabled={isSubmitting}
              rows={5}
              placeholder={t.input.placeholder}
              className="w-full resize-y rounded-lg border border-input bg-slate-50/60 px-4 py-3 text-sm leading-relaxed text-foreground placeholder:text-muted-foreground focus:bg-white focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary disabled:opacity-60"
            />
          </div>

          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <LanguageSelector
              value={reportLanguage}
              onChange={setReportLanguage}
              disabled={isSubmitting}
            />

            <Button
              type="submit"
              size="lg"
              disabled={isSubmitting || !message.trim()}
              className="gap-2 sm:w-auto w-full"
            >
              {isSubmitting ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  {t.input.submitting}
                </>
              ) : (
                <>
                  {t.input.submit}
                  <ArrowRight className="h-4 w-4 rtl:rotate-180" />
                </>
              )}
            </Button>
          </div>

          {error && (
            <div className="flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-sm text-rose-800">
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <div className="border-t border-border/70 pt-3.5">
            <div className="flex flex-wrap items-center gap-2">
              <span className="inline-flex items-center gap-1 text-xs text-muted-foreground">
                <Sparkles className="h-3.5 w-3.5" />
                {t.input.samplesLabel}
              </span>
              {samples.map((sample) => (
                <button
                  key={sample.key}
                  type="button"
                  disabled={isSubmitting}
                  onClick={() => {
                    setMessage(sample.text);
                    setReportLanguage(sample.lang);
                    setError(null);
                  }}
                  className="rounded-full border border-border bg-white px-3 py-1 text-xs font-medium text-slate-700 transition-colors hover:border-primary/40 hover:bg-primary/5 hover:text-primary"
                >
                  {sample.label}
                </button>
              ))}
            </div>
          </div>
        </form>
      </CardContent>
    </Card>
  );
}
