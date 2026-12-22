"use client";

import React, { useState } from "react";
import {
  FileSearch,
  FileText,
  Image as ImageIcon,
  Languages,
  Scale,
  ShieldAlert,
  Video,
} from "lucide-react";
import { useI18n } from "@/components/i18n-provider";
import { MessageInput } from "@/components/message-input";
import { MediaUpload } from "@/components/media-upload";
import { cn } from "@/lib/utils";

type InvestigationMode = "text" | "image" | "video";

export function HomeView() {
  const { t } = useI18n();
  const [mode, setMode] = useState<InvestigationMode>("text");

  const modes: {
    id: InvestigationMode;
    label: string;
    icon: React.ComponentType<{ className?: string }>;
  }[] = [
    { id: "text", label: t.media.modes.text, icon: FileText },
    { id: "image", label: t.media.modes.image, icon: ImageIcon },
    { id: "video", label: t.media.modes.video, icon: Video },
  ];

  const pillars = [
    {
      icon: Languages,
      title: t.home.pillars.multilingual.title,
      description: t.home.pillars.multilingual.description,
    },
    {
      icon: Scale,
      title: t.home.pillars.separation.title,
      description: t.home.pillars.separation.description,
    },
    {
      icon: FileSearch,
      title: t.home.pillars.evidence.title,
      description: t.home.pillars.evidence.description,
    },
    {
      icon: ShieldAlert,
      title: t.home.pillars.tone.title,
      description: t.home.pillars.tone.description,
    },
  ];

  return (
    <div className="mx-auto max-w-5xl px-4 py-12 sm:px-6 sm:py-16">
      <div className="mx-auto max-w-3xl text-center space-y-4 mb-8">
        <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 sm:text-5xl">
          {t.home.heroLine1}
          <br />
          <span className="text-primary">{t.home.heroLine2}</span>
        </h1>
        <p className="text-base sm:text-lg text-slate-600 leading-relaxed">
          {t.home.heroDescription}
        </p>
      </div>

      <div className="mx-auto max-w-3xl space-y-4">
        <div
          role="tablist"
          aria-label={t.home.heroLine2}
          className="grid grid-cols-3 gap-1.5 rounded-xl border border-border bg-white p-1.5 shadow-sm"
        >
          {modes.map((m) => {
            const Icon = m.icon;
            const active = mode === m.id;
            return (
              <button
                key={m.id}
                type="button"
                role="tab"
                aria-selected={active}
                onClick={() => setMode(m.id)}
                className={cn(
                  "flex items-center justify-center gap-2 rounded-lg px-3 py-2.5 text-xs sm:text-sm font-semibold transition-all",
                  active
                    ? "bg-primary text-white shadow-sm"
                    : "text-slate-600 hover:bg-muted hover:text-foreground"
                )}
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span className="truncate">{m.label}</span>
              </button>
            );
          })}
        </div>

        {mode === "text" && <MessageInput />}
        {mode === "image" && <MediaUpload mediaType="image" />}
        {mode === "video" && <MediaUpload mediaType="video" />}
      </div>

      <div className="mt-14 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {pillars.map((pillar) => {
          const Icon = pillar.icon;
          return (
            <div
              key={pillar.title}
              className="rounded-xl border border-border bg-white p-5 shadow-sm"
            >
              <div className="mb-3 inline-flex h-9 w-9 items-center justify-center rounded-lg bg-primary/10 text-primary">
                <Icon className="h-5 w-5" />
              </div>
              <h2 className="text-sm font-semibold text-slate-900">
                {pillar.title}
              </h2>
              <p className="mt-1.5 text-xs leading-relaxed text-slate-600">
                {pillar.description}
              </p>
            </div>
          );
        })}
      </div>
    </div>
  );
}
