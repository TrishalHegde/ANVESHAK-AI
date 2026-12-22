"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import {
  AlertCircle,
  ArrowLeft,
  Clock,
  ExternalLink,
  FileAudio,
  FileText,
  Info,
  Loader2,
  ShieldCheck,
} from "lucide-react";
import { getMediaInvestigation } from "@/lib/api";
import type { MediaInvestigationReportResponse } from "@/lib/types";
import { useI18n } from "@/components/i18n-provider";
import { ClaimAnalysis } from "@/components/claim-analysis";
import { CitationList } from "@/components/citation-list";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { formatLabel } from "@/lib/utils";

function dimensionBadgeVariant(
  label?: string | null
): "success" | "danger" | "warning" | "info" | "neutral" {
  switch ((label || "").toUpperCase()) {
    case "TRUE":
    case "SUPPORTED":
    case "AUTHENTICITY_SUPPORTED":
    case "VALID":
      return "success";
    case "FALSE":
    case "MANIPULATION_DETECTED":
    case "SYNTHETIC_MEDIA_SUSPECTED":
    case "INVALID":
      return "danger";
    case "PARTIALLY_TRUE":
    case "MISLEADING":
    case "INCONCLUSIVE":
      return "warning";
    case "MIXED":
      return "info";
    default:
      return "neutral";
  }
}

export default function MediaInvestigationPage() {
  const { t } = useI18n();
  const params = useParams<{ id: string }>();
  const id = params?.id;

  const [report, setReport] =
    useState<MediaInvestigationReportResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    let active = true;
    let timer: ReturnType<typeof setTimeout> | null = null;

    const poll = async () => {
      try {
        const data = await getMediaInvestigation(id);
        if (!active) return;
        setReport(data);
        setError(null);
        if (data.status === "processing") {
          timer = setTimeout(poll, 2000);
        }
      } catch (err) {
        if (!active) return;
        setError(err instanceof Error ? err.message : t.report.loadErrorFallback);
      }
    };

    poll();
    return () => {
      active = false;
      if (timer) clearTimeout(timer);
    };
  }, [id, t.report.loadErrorFallback]);

  const dims = report?.final_assessment;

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
            </div>
          </CardContent>
        </Card>
      )}

      {!error && (!report || report.status === "processing") && (
        <Card className="mx-auto max-w-2xl">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Loader2 className="h-5 w-5 animate-spin text-primary shrink-0" />
              {t.media.processingTitle}
            </CardTitle>
            <CardDescription>{t.media.processingDescription}</CardDescription>
          </CardHeader>
          <CardContent>
            <Badge variant="info">
              {formatLabel(report?.current_stage || "queued")}
            </Badge>
          </CardContent>
        </Card>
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
            </div>
          </CardContent>
        </Card>
      )}

      {!error && report && report.status === "completed" && (
        <div className="space-y-6">
          {/* G. Final 5-Dimension Assessment (never collapsed into one score) */}
          <Card className="border-2 border-primary/20">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <ShieldCheck className="h-5 w-5 text-primary shrink-0" />
                {t.media.dimensionsHeading}
              </CardTitle>
              <CardDescription>{t.media.notAssessedNote}</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
                {[
                  {
                    label: t.media.dimensions.authenticity,
                    value: dims?.media_authenticity || "NOT_ASSESSED",
                  },
                  {
                    label: t.media.dimensions.context,
                    value: dims?.context_accuracy || "UNVERIFIED",
                  },
                  {
                    label: t.media.dimensions.claims,
                    value: dims?.claim_accuracy || "UNVERIFIED",
                  },
                  {
                    label: t.media.dimensions.attribution,
                    value: dims?.attribution_accuracy || "NOT_ASSESSED",
                  },
                  {
                    label: t.media.dimensions.provenance,
                    value: dims?.provenance_status || "UNAVAILABLE",
                  },
                ].map((d) => (
                  <div
                    key={d.label}
                    className="rounded-lg border border-border bg-slate-50 p-3 space-y-1.5"
                  >
                    <p className="text-[11px] font-semibold uppercase tracking-wider text-muted-foreground">
                      {d.label}
                    </p>
                    <Badge variant={dimensionBadgeVariant(d.value)}>
                      {formatLabel(d.value)}
                    </Badge>
                  </div>
                ))}
              </div>

              {report.summary && (
                <p dir="auto" className="text-sm leading-relaxed text-slate-800">
                  {report.summary}
                </p>
              )}
              {report.recommendation && (
                <div className="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-800">
                  <strong className="me-1">{t.verdict.recommendationLabel}:</strong>
                  <span dir="auto">{report.recommendation}</span>
                </div>
              )}
            </CardContent>
          </Card>

          {/* A. Media Information */}
          {report.media_info && (
            <Card>
              <CardHeader>
                <CardTitle className="text-base">{t.media.mediaInfoTitle}</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3 text-xs">
                <div className="grid gap-2 sm:grid-cols-3 lg:grid-cols-4" dir="ltr">
                  <div className="rounded-md bg-slate-50 p-2.5 border border-border/60">
                    <span className="block text-muted-foreground">Type</span>
                    <span className="font-semibold uppercase">{report.media_info.media_type}</span>
                  </div>
                  <div className="rounded-md bg-slate-50 p-2.5 border border-border/60">
                    <span className="block text-muted-foreground">Format</span>
                    <span className="font-semibold">{report.media_info.mime_type}</span>
                  </div>
                  <div className="rounded-md bg-slate-50 p-2.5 border border-border/60">
                    <span className="block text-muted-foreground">Resolution</span>
                    <span className="font-semibold">
                      {report.media_info.width && report.media_info.height
                        ? `${report.media_info.width}×${report.media_info.height}`
                        : "—"}
                    </span>
                  </div>
                  {report.media_info.media_type === "video" && (
                    <div className="rounded-md bg-slate-50 p-2.5 border border-border/60">
                      <span className="block text-muted-foreground">Duration</span>
                      <span className="font-semibold">
                        {report.media_info.duration_seconds != null
                          ? `${report.media_info.duration_seconds}s`
                          : "—"}
                      </span>
                    </div>
                  )}
                  <div className="rounded-md bg-slate-50 p-2.5 border border-border/60 sm:col-span-2">
                    <span className="block text-muted-foreground">SHA-256</span>
                    <span className="font-mono break-all text-[11px]">
                      {report.media_info.sha256_hash}
                    </span>
                  </div>
                  {report.media_info.perceptual_hash && (
                    <div className="rounded-md bg-slate-50 p-2.5 border border-border/60 sm:col-span-2">
                      <span className="block text-muted-foreground">Perceptual Hash (dHash)</span>
                      <span className="font-mono text-[11px]">
                        {report.media_info.perceptual_hash}
                      </span>
                    </div>
                  )}
                </div>
                {report.media_info.metadata_note && (
                  <p className="text-muted-foreground">{report.media_info.metadata_note}</p>
                )}
              </CardContent>
            </Card>
          )}

          {/* B. Media Authenticity & Provenance */}
          {report.authenticity && (
            <Card>
              <CardHeader>
                <CardTitle className="text-base">{t.media.authenticityTitle}</CardTitle>
                <CardDescription>{report.authenticity.summary}</CardDescription>
              </CardHeader>
              <CardContent className="space-y-3">
                {report.authenticity.detector_findings.map((f, idx) => (
                  <div
                    key={idx}
                    className="rounded-lg border border-border bg-slate-50/70 p-3 space-y-1 text-xs"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="font-semibold text-foreground">
                        {formatLabel(f.detection_method)} ({f.model_or_tool})
                      </span>
                      <Badge variant={dimensionBadgeVariant(f.result)}>
                        {formatLabel(f.result)}
                      </Badge>
                    </div>
                    <p className="text-muted-foreground">{f.limitations}</p>
                  </div>
                ))}
                <div className="rounded-lg border border-amber-200 bg-amber-50/60 p-3 text-xs text-amber-900 space-y-1">
                  <p className="font-semibold">{t.media.limitationsHeading}</p>
                  <ul className="list-disc ps-5 space-y-0.5">
                    {report.authenticity.limitations.map((lim, i) => (
                      <li key={i}>{lim}</li>
                    ))}
                  </ul>
                </div>
              </CardContent>
            </Card>
          )}

          {/* C. Context Verification */}
          {report.context_verification && (
            <Card>
              <CardHeader>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <CardTitle className="text-base">{t.media.contextTitle}</CardTitle>
                  <Badge
                    variant={dimensionBadgeVariant(
                      report.context_verification.context_accuracy
                    )}
                  >
                    {formatLabel(report.context_verification.context_accuracy)}
                  </Badge>
                </div>
                <CardDescription>
                  {report.context_verification.explanation}
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-3">
                <p className="text-xs text-muted-foreground flex items-start gap-1.5">
                  <Info className="h-3.5 w-3.5 shrink-0 mt-0.5" />
                  <span>{report.context_verification.reverse_search_note}</span>
                </p>
                {report.context_verification.earlier_appearances.length === 0 ? (
                  <p className="text-xs text-muted-foreground">
                    {t.media.noEarlierMatches}
                  </p>
                ) : (
                  <div className="grid gap-2.5 md:grid-cols-2">
                    {report.context_verification.earlier_appearances.map((app) => (
                      <div
                        key={app.url}
                        className="rounded-lg border border-border bg-white p-3 space-y-1 text-xs"
                      >
                        <div className="flex items-start justify-between gap-2">
                          <a
                            href={app.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="font-semibold text-primary hover:underline inline-flex items-start gap-1"
                          >
                            <span dir="auto">{app.title}</span>
                            <ExternalLink className="h-3 w-3 shrink-0 mt-0.5" />
                          </a>
                          <Badge variant="outline" className="text-[10px]">
                            {formatLabel(app.match_type)}
                          </Badge>
                        </div>
                        {app.similarity_note && (
                          <p className="text-muted-foreground">{app.similarity_note}</p>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          )}

          {/* OCR & Transcript */}
          <div className="grid gap-4 md:grid-cols-2">
            {report.ocr && (
              <Card>
                <CardHeader className="pb-3">
                  <CardTitle className="flex items-center gap-2 text-base">
                    <FileText className="h-4 w-4 text-primary shrink-0" />
                    {t.media.ocrTitle}
                  </CardTitle>
                </CardHeader>
                <CardContent className="text-xs space-y-2">
                  <Badge variant="neutral">{formatLabel(report.ocr.status)}</Badge>
                  {report.ocr.raw_text ? (
                    <p dir="auto" className="whitespace-pre-wrap rounded bg-slate-50 p-3 border border-border/60">
                      {report.ocr.raw_text}
                    </p>
                  ) : (
                    <p className="text-muted-foreground">{report.ocr.note || "—"}</p>
                  )}
                </CardContent>
              </Card>
            )}

            {report.media_type === "video" && report.transcript && (
              <Card>
                <CardHeader className="pb-3">
                  <CardTitle className="flex items-center gap-2 text-base">
                    <FileAudio className="h-4 w-4 text-primary shrink-0" />
                    {t.media.transcriptTitle}
                  </CardTitle>
                </CardHeader>
                <CardContent className="text-xs space-y-2">
                  <Badge variant="neutral">{formatLabel(report.transcript.status)}</Badge>
                  {report.transcript.full_text ? (
                    <p dir="auto" className="whitespace-pre-wrap rounded bg-slate-50 p-3 border border-border/60">
                      {report.transcript.full_text}
                    </p>
                  ) : (
                    <p className="text-muted-foreground">{report.transcript.note || "—"}</p>
                  )}
                </CardContent>
              </Card>
            )}
          </div>

          {/* E. Video Timeline */}
          {report.media_type === "video" && report.timeline.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-base">
                  <Clock className="h-4 w-4 text-primary shrink-0" />
                  {t.media.timelineTitle}
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {report.timeline.map((entry) => (
                  <div
                    key={entry.frame_index}
                    className="rounded-lg border border-border bg-slate-50/70 p-3.5 text-xs space-y-1.5"
                  >
                    <Badge variant="info" dir="ltr">
                      {entry.timestamp_label}
                    </Badge>
                    {entry.visual_description && (
                      <p dir="auto" className="text-slate-800">
                        {entry.visual_description}
                      </p>
                    )}
                    {entry.ocr_text && (
                      <p dir="auto" className="text-muted-foreground">
                        <strong>OCR:</strong> {entry.ocr_text}
                      </p>
                    )}
                    {entry.transcript_excerpt && (
                      <p dir="auto" className="italic text-slate-600">
                        “{entry.transcript_excerpt}”
                      </p>
                    )}
                  </div>
                ))}
              </CardContent>
            </Card>
          )}

          {/* Cross-Modal Signals */}
          {report.cross_modal_signals.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle className="text-base">{t.media.crossModalTitle}</CardTitle>
              </CardHeader>
              <CardContent className="space-y-2">
                {report.cross_modal_signals.map((sig, i) => (
                  <div
                    key={i}
                    className="rounded-lg border border-border bg-slate-50 p-3 text-xs space-y-1"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-semibold">{formatLabel(sig.signal_type)}</span>
                      <Badge variant="warning">{formatLabel(sig.severity)}</Badge>
                    </div>
                    <p className="text-muted-foreground">{sig.description}</p>
                  </div>
                ))}
              </CardContent>
            </Card>
          )}

          {/* D. Claim-by-Claim Verification */}
          <ClaimAnalysis statements={report.statements} />

          {/* F. Evidence & Citations */}
          <CitationList sources={report.evidence} />
        </div>
      )}
    </div>
  );
}
