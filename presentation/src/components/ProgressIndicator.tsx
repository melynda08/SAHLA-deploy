import React, { useState } from 'react';
import { SLIDES_META, TOTAL_SLIDES } from '../data/slidesMeta';

export interface ProgressIndicatorProps {
  currentSlide: number;
  currentStep: number;
  onGoToSlide: (index: number) => void;
  onSelectStep: (step: number) => void;
  isFullscreen: boolean;
  onToggleFullscreen: () => void;
}

export const ProgressIndicator: React.FC<ProgressIndicatorProps> = ({
  currentSlide,
  currentStep,
  onGoToSlide,
  onSelectStep,
  isFullscreen,
  onToggleFullscreen,
}) => {
  const [hovered, setHovered] = useState(false);

  const maxStep = SLIDES_META[currentSlide]?.maxStep ?? 1;
  // Smooth continuous progress across slides + intra-slide highlight steps
  const slideFraction = (currentStep / Math.max(maxStep + 1, 1));
  const progressPercent = ((currentSlide + slideFraction + 1 / (maxStep + 1)) / TOTAL_SLIDES) * 100;

  const formattedCurrent = String(currentSlide + 1).padStart(2, '0');
  const formattedTotal = String(TOTAL_SLIDES).padStart(2, '0');

  return (
    <div
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
      onClick={(e) => e.stopPropagation()}
      style={{
        position: 'fixed',
        left: 0,
        right: 0,
        bottom: 0,
        zIndex: 20,
        padding: '18px 28px 14px 28px',
        display: 'flex',
        flexDirection: 'column',
        gap: '10px',
        pointerEvents: 'auto',
      }}
    >
      {/* Discreet footer row */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          minHeight: '20px',
        }}
      >
        {/* Left: Quiet SAHLA wordmark on content slides */}
        <div
          style={{
            fontFamily: 'var(--font-display)',
            fontSize: '11px',
            fontWeight: 500,
            letterSpacing: '0.28em',
            color: 'rgba(183, 200, 197, 0.36)',
            opacity: currentSlide === 0 || currentSlide === TOTAL_SLIDES - 1 ? 0 : 1,
            transition: 'opacity 500ms var(--ease-cinematic)',
          }}
        >
          SAHLA
        </div>

        {/* Center: Hover-only clickable slide pips for Q&A quick navigation */}
        <div
          role="tablist"
          aria-label="Slide navigation"
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            opacity: hovered ? 0.92 : 0,
            transform: hovered ? 'translateY(0)' : 'translateY(3px)',
            transition: 'opacity 320ms ease, transform 320ms ease',
            pointerEvents: hovered ? 'auto' : 'none',
          }}
        >
          {SLIDES_META.map((slide) => {
            const active = slide.index === currentSlide;
            return (
              <button
                key={slide.code}
                type="button"
                role="tab"
                aria-selected={active}
                aria-label={`Go to slide ${slide.code}: ${slide.label}`}
                title={`${slide.code} — ${slide.label}`}
                onClick={() => onGoToSlide(slide.index)}
                style={{
                  padding: '6px 3px',
                  display: 'flex',
                  alignItems: 'center',
                }}
              >
                <span
                  style={{
                    display: 'block',
                    height: '3px',
                    width: active ? '22px' : '8px',
                    borderRadius: '2px',
                    backgroundColor: active
                      ? 'var(--accent-highlight)'
                      : 'rgba(183, 200, 197, 0.32)',
                    transition: 'width 280ms var(--ease-cinematic), background-color 280ms ease',
                  }}
                />
              </button>
            );
          })}
        </div>

        {/* Right: Discreet intra-slide step dots + fullscreen toggle + slide counter */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '14px',
          }}
        >
          {/* Subtle step indicator dots for current slide */}
          <div
            aria-label={`Highlight step ${currentStep} of ${maxStep}`}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '5px',
            }}
          >
            {Array.from({ length: maxStep }, (_, i) => {
              const stepNum = i + 1;
              const isActive = currentStep === stepNum;
              const isVisited = currentStep > stepNum;
              return (
                <button
                  key={stepNum}
                  type="button"
                  aria-label={`Highlight step ${stepNum}`}
                  title={`Step ${stepNum} / ${maxStep}`}
                  onClick={() => onSelectStep(isActive ? 0 : stepNum)}
                  style={{
                    padding: '4px 1px',
                    display: 'flex',
                    alignItems: 'center',
                  }}
                >
                  <span
                    style={{
                      display: 'block',
                      height: '4px',
                      width: isActive ? '14px' : '4px',
                      borderRadius: '99px',
                      backgroundColor: isActive
                        ? 'var(--accent-highlight)'
                        : isVisited
                          ? 'rgba(131, 201, 189, 0.45)'
                          : 'rgba(183, 200, 197, 0.2)',
                      transition:
                        'width 320ms var(--ease-cinematic), background-color 320ms ease',
                    }}
                  />
                </button>
              );
            })}
          </div>

          <button
            type="button"
            onClick={onToggleFullscreen}
            aria-label={isFullscreen ? 'Exit fullscreen' : 'Enter fullscreen'}
            title={isFullscreen ? 'Exit fullscreen (Esc)' : 'Enter fullscreen (F)'}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              justifyContent: 'center',
              width: '22px',
              height: '22px',
              color: 'rgba(183, 200, 197, 0.72)',
              opacity: hovered ? 0.85 : 0.18,
              transition: 'opacity 280ms ease, color 280ms ease',
            }}
          >
            {isFullscreen ? (
              <svg width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.35">
                <path d="M6 2v4H2M10 2v4h4M6 14v-4H2M10 14v-4h4" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
            ) : (
              <svg width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.35">
                <path d="M2 6V2h4M14 6V2h-4M2 10v4h4M14 10v4h-4" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
            )}
          </button>

          <div
            aria-live="polite"
            style={{
              fontFamily: 'var(--font-mono)',
              fontSize: '11px',
              letterSpacing: '0.14em',
              color: 'rgba(183, 200, 197, 0.56)',
            }}
          >
            <span style={{ color: 'rgba(240, 244, 241, 0.84)' }}>{formattedCurrent}</span>
            <span style={{ margin: '0 4px', opacity: 0.45 }}>/</span>
            <span>{formattedTotal}</span>
          </div>
        </div>
      </div>

      {/* Whisper-thin continuous progress bar along very bottom edge */}
      <div
        aria-hidden="true"
        style={{
          position: 'fixed',
          left: 0,
          right: 0,
          bottom: 0,
          height: '2px',
          backgroundColor: 'rgba(24, 56, 60, 0.45)',
        }}
      >
        <div
          style={{
            height: '100%',
            width: `${Math.min(100, progressPercent)}%`,
            background:
              'linear-gradient(90deg, rgba(131, 201, 189, 0.45) 0%, rgba(131, 201, 189, 0.92) 100%)',
            transition: 'width 520ms var(--ease-cinematic)',
          }}
        />
      </div>
    </div>
  );
};
