import React from "react";

/**
 * Drop-in Bloxbot panel. Run `python -m studios.effects_pipeline.server` on the
 * same desktop first. The embedded studio is the same persistent project UI
 * used by the standalone browser, not a second/forked editor.
 */
export type ScultaEffectsPanelProps = {
  endpoint?: string;
  className?: string;
  height?: string | number;
};

export function ScultaEffectsPanel({
  endpoint = "http://127.0.0.1:8765",
  className,
  height = "100%",
}: ScultaEffectsPanelProps) {
  const src = endpoint.replace(/\/$/, "");
  return (
    <iframe
      title="Sculta VFX and SFX Studio"
      src={src}
      className={className}
      style={{ width: "100%", height, minHeight: 640, border: 0, borderRadius: 12 }}
      allow="autoplay"
      loading="lazy"
    />
  );
}

export default ScultaEffectsPanel;
