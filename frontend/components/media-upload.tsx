"use client";

import React, { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import {
  AlertCircle,
  ArrowRight,
  Image as ImageIcon,
  Loader2,
  Trash2,
  Upload,
  Video,
} from "lucide-react";
import { createMediaInvestigation } from "@/lib/api";
import type { MediaType, ReportLanguage } from "@/lib/types";
import { useI18n } from "@/components/i18n-provider";
import { LanguageSelector } from "@/components/language-selector";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { cn } from "@/lib/utils";

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export function MediaUpload({ mediaType }: { mediaType: MediaType }) {
  const router = useRouter();
  const { t } = useI18n();
  const inputRef = useRef<HTMLInputElement>(null);

  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [videoDuration, setVideoDuration] = useState<number | null>(null);
  const [accompanyingMessage, setAccompanyingMessage] = useState("");
  const [reportLanguage, setReportLanguage] = useState<ReportLanguage>("en");
  const [isDragging, setIsDragging] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setFile(null);
    setPreviewUrl(null);
    setVideoDuration(null);
    setError(null);
  }, [mediaType]);

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  const accept =
    mediaType === "image"
      ? "image/jpeg,image/png,image/webp,.jpg,.jpeg,.png,.webp"
      : "video/mp4,video/quicktime,video/webm,.mp4,.mov,.webm";

  const assignFile = (selected: File | null) => {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setError(null);
    setVideoDuration(null);
    if (!selected) {
      setFile(null);
      setPreviewUrl(null);
      return;
    }
    setFile(selected);
    setPreviewUrl(URL.createObjectURL(selected));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) {
      setError(t.media.missingFileError);
      return;
    }
    setError(null);
    setIsSubmitting(true);
    try {
      const res = await createMediaInvestigation({
        file,
        expectedMediaType: mediaType,
        accompanyingMessage: accompanyingMessage.trim(),
        reportLanguage,
      });
      router.push(`/media/${res.investigation_id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : t.input.submitError);
      setIsSubmitting(false);
    }
  };

  return (
    <Card className="border-slate-200/90 shadow-md">
      <CardContent className="p-5 sm:p-6">
        <form onSubmit={handleSubmit} className="space-y-4">
          {!file ? (
            <div
              onDragOver={(e) => {
                e.preventDefault();
                setIsDragging(true);
              }}
              onDragLeave={() => setIsDragging(false)}
              onDrop={(e) => {
                e.preventDefault();
                setIsDragging(false);
                const dropped = e.dataTransfer.files?.[0] ?? null;
                assignFile(dropped);
              }}
              onClick={() => inputRef.current?.click()}
              role="button"
              tabIndex={0}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") inputRef.current?.click();
              }}
              className={cn(
                "flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-10 text-center transition-colors",
                isDragging
                  ? "border-primary bg-primary/5"
                  : "border-slate-300 bg-slate-50/70 hover:border-primary/50 hover:bg-slate-50"
              )}
            >
              <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-full bg-white shadow-sm border border-border">
                {mediaType === "image" ? (
                  <ImageIcon className="h-6 w-6 text-primary" />
                ) : (
                  <Video className="h-6 w-6 text-primary" />
                )}
              </div>
              <p className="text-sm font-semibold text-foreground">
                {mediaType === "image" ? t.media.dropImage : t.media.dropVideo}
              </p>
              <p className="mt-1 text-xs text-muted-foreground">
                {mediaType === "image"
                  ? t.media.formatsImage
                  : t.media.formatsVideo}
              </p>
              <span className="mt-3 inline-flex items-center gap-1.5 rounded-full border border-border bg-white px-3 py-1 text-xs font-medium text-slate-700">
                <Upload className="h-3.5 w-3.5" />
                {file ? "" : mediaType === "image" ? t.media.submitImage : t.media.submitVideo}
              </span>
            </div>
          ) : (
            <div className="rounded-xl border border-border bg-slate-50/60 p-4 space-y-3">
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <p className="truncate text-sm font-semibold text-foreground" dir="ltr">
                    {file.name}
                  </p>
                  <p className="text-xs text-muted-foreground" dir="ltr">
                    {formatBytes(file.size)}
                    {videoDuration !== null ? ` · ${videoDuration.toFixed(1)}s` : ""}
                  </p>
                </div>
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  disabled={isSubmitting}
                  onClick={() => assignFile(null)}
                  className="gap-1.5 shrink-0"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                  {t.media.removeFile}
                </Button>
              </div>

              {previewUrl && mediaType === "image" && (
                // eslint-disable-next-line @next/next/no-img-element
                <img
                  src={previewUrl}
                  alt={file.name}
                  className="max-h-64 w-full rounded-lg border border-border object-contain bg-white"
                />
              )}

              {previewUrl && mediaType === "video" && (
                <video
                  src={previewUrl}
                  controls
                  onLoadedMetadata={(e) => {
                    const dur = e.currentTarget.duration;
                    if (Number.isFinite(dur)) setVideoDuration(dur);
                  }}
                  className="max-h-64 w-full rounded-lg border border-border bg-black"
                />
              )}
            </div>
          )}

          <input
            ref={inputRef}
            type="file"
            accept={accept}
            className="hidden"
            onChange={(e) => assignFile(e.target.files?.[0] ?? null)}
          />

          <div className="space-y-2">
            <label
              htmlFor="media-accompanying-message"
              className="block text-sm font-medium text-foreground"
            >
              {t.media.accompanyingLabel}
            </label>
            <textarea
              id="media-accompanying-message"
              dir="auto"
              rows={3}
              disabled={isSubmitting}
              value={accompanyingMessage}
              onChange={(e) => setAccompanyingMessage(e.target.value)}
              placeholder={t.media.accompanyingPlaceholder}
              className="w-full resize-y rounded-lg border border-input bg-slate-50/60 px-4 py-2.5 text-sm leading-relaxed text-foreground placeholder:text-muted-foreground focus:bg-white focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary disabled:opacity-60"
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
              disabled={isSubmitting || !file}
              className="gap-2 sm:w-auto w-full"
            >
              {isSubmitting ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  {t.media.uploading}
                </>
              ) : (
                <>
                  {mediaType === "image"
                    ? t.media.submitImage
                    : t.media.submitVideo}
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
        </form>
      </CardContent>
    </Card>
  );
}
