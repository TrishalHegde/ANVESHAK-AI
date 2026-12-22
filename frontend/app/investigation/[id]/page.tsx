"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { AlertCircle, ArrowLeft, Info, Quote } from "lucide-react";
import { getInvestigation } from "@/lib/api";
import type { InvestigationReportResponse } from "@/lib/types";
import { useI18n } from "@/components/i18n-provider";
import { InvestigationProgress } from "@/components/investigation-progress";
import { VerdictCard } from "@/components/verdict-card";
import { StatementVerification } from "@/components/statement-verification";
import { ClaimAnalysis } from "@/components/claim-analysis";
import { EmotionAnalysis } from "@/components/emotion-analysis";
import { PhraseAnalysis } from "@/components/phrase-analysis";
import { CitationList } from "@/components/citation-list";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { formatLabel } from "@/lib/utils";

export default function InvestigationPage() {
  const { t } = useI18n();
  const params = useParams<{ id: string }>();
  const id = params?.id;

  const [report, setReport] = useState<InvestigationReportResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    let active = true;
    let timer: ReturnType<typeof setTimeout> | null = null;

    const poll = async () => {
      try {
        const data = await getInvestigation(id);
        if (!active) return;
        setReport(data);
        setError(null);
        if (data.status === "processing") {
          timer = setTimeout(poll, 2000);
        }
      } catch (err) {
        if (!active) return;
        setError(
          err instanceof Error ? err.message : t.report.loadErrorFallback
        );
      }
    };

    poll();

    return () => {
      active = false;
      if (timer) clearTimeout(timer);
    };
  }, [id, t.report.loadErrorFallback]);

  return (
    <div className="mx-auto max-w-5xl px-4 py-8 sm:px-6 sm:py-10 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <Link href="/">
          <Button variant="ghost" size="sm" className="gap-1.5 -ms-2">
            <ArrowLeft className="h-4 w-4 rtl:rotate-180" />
            {t.report.newInvestigation}
          </Button>
        </Link>
        {report?.metadata?.model_name && (
          <span className="text-[11px] text-muted-foreground" dir="ltr">
            {t.report.modelLabel}: {report.metadata.model_name} ·{" "}
            {t.report.promptVersionLabel}
            {report.metadata.prompt_version || "1.0.0"}
          </span>
        )}
      </div>

      {error && (
        <Card className="border-rose-200 bg-rose-50">
          <CardContent className="p-6 flex items-start gap-3 text-rose-800">
            <AlertCircle className="h-5 w-5 shrink-0 mt-0.5" />
            <div className="space-y-2">
              <p className="font-semibold">{t.report.loadErrorTitle}</p>
              <p className="text-sm">{error}</p>
              <Link href="/">
                <Button variant="outline" size="sm" className="mt-2">
                  {t.report.returnHome}
                </Button>
              </Link>
            </div>
          </CardContent>
        </Card>
      )}

      {!error && (!report || report.status === "processing") && (
        <div className="py-6">
          <InvestigationProgress currentStage={report?.current_stage} />
        </div>
      )}

      {!error && report && report.status === "failed" && (
        <Card className="border-rose-200 bg-rose-50">
          <CardContent className="p-6 flex items-start gap-3 text-rose-800">
            <AlertCircle className="h-5 w-5 shrink-0 mt-0.5" />
            <div className="space-y-2">
              <p className="font-semibold">{t.report.failedTitle}</p>
              <p className="text-sm">
                {report.error_message || t.report.failedFallback}
              </p>
              <Link href="/">
                <Button variant="outline" size="sm" className="mt-2">
                  {t.report.tryAnother}
                </Button>
              </Link>
            </div>
          </CardContent>
        </Card>
      )}

      {!error && report && report.status === "completed" && (
        <div className="space-y-6">
          <VerdictCard
            verdict={report.verdict}
            summary={report.summary}
            recommendation={report.recommendation}
            detectedLanguage={report.language}
            reportLanguage={report.report_language}
            subject={report.interpretation?.subject}
            messageType={report.interpretation?.message_type}
          />

          {report.domain_analysis && (
            <Card className="border-primary/20">
              <CardHeader className="pb-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <CardTitle className="text-base">
                    {formatLabel(report.role || "general")} · {formatLabel(report.category || "")}
                  </CardTitle>
                  {report.risk_classification && (
                    <Badge variant="warning">{formatLabel(report.risk_classification)}</Badge>
                  )}
                </div>
              </CardHeader>
              <CardContent className="text-xs space-y-2">
                <pre className="overflow-x-auto rounded-lg bg-slate-50 p-3 border border-border/70 text-[11px] leading-relaxed" dir="ltr">
                  {JSON.stringify(report.domain_analysis, null, 2)}
                </pre>
              </CardContent>
            </Card>
          )}

          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="flex items-center gap-2 text-base">
                <Quote className="h-4 w-4 text-muted-foreground shrink-0" />
                {t.report.originalMessageTitle}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p
                dir="auto"
                className="whitespace-pre-wrap rounded-lg bg-slate-50 p-4 text-sm leading-relaxed text-slate-800 border border-border/70"
              >
                {report.original_message}
              </p>
            </CardContent>
          </Card>

          <StatementVerification statements={report.statements} />

          <ClaimAnalysis statements={report.statements} />

          <section className="space-y-3">
            <div className="flex items-center gap-2 rounded-lg border border-sky-200 bg-sky-50/70 px-4 py-2.5 text-xs text-sky-900">
              <Info className="h-4 w-4 shrink-0 text-sky-700" />
              <span>
                <strong>{t.report.linguisticBannerTitle}</strong>{" "}
                {t.report.linguisticBannerBody}
              </span>
            </div>
            <div className="grid gap-4 lg:grid-cols-2">
              <PhraseAnalysis
                signals={report.linguistic_analysis?.critical_phrases || []}
                patterns={report.linguistic_analysis?.behavioural_patterns || []}
              />
              <EmotionAnalysis
                emotions={report.linguistic_analysis?.emotion_analysis || []}
              />
            </div>
          </section>

          <CitationList sources={report.sources} />
        </div>
      )}
    </div>
  );
}
