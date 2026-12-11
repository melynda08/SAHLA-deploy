import React, { useEffect, useRef, useState } from 'react';
import { SLIDES_META, TOTAL_SLIDES } from '../data/slidesMeta';

export interface NavigationProps {
  currentSlide: number;
  currentStep: number;
  onNextStep: () => void;
  onPrevStep: () => void;
  onNextSlide: () => void;
  onPrevSlide: () => void;
  onGoToSlide: (index: number) => void;
  onToggleFullscreen: () => void;
  onExitFullscreen: () => void;
}

export const Navigation: React.FC<NavigationProps> = ({
  currentSlide,
  currentStep,
  onNextStep,
  onPrevStep,
  onNextSlide,
  onPrevSlide,
  onGoToSlide,
  onToggleFullscreen,
  onExitFullscreen,
}) => {
  const [hoverEdge, setHoverEdge] = useState<'left' | 'right' | null>(null);
  const touchStartXRef = useRef<number | null>(null);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement | null)?.tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA') return;

      if (e.key === 'PageDown' || (e.key === 'ArrowRight' && e.shiftKey)) {
        e.preventDefault();
        onNextSlide();
      } else if (e.key === 'PageUp' || (e.key === 'ArrowLeft' && e.shiftKey)) {
        e.preventDefault();
        onPrevSlide();
      } else if (e.key === 'ArrowRight' || e.key === ' ') {
        e.preventDefault();
        onNextStep();
      } else if (e.key === 'ArrowLeft' || e.key === 'Backspace') {
        e.preventDefault();
        onPrevStep();
      } else if (e.key === 'Home') {
        e.preventDefault();
        onGoToSlide(0);
      } else if (e.key === 'End') {
        e.preventDefault();
        onGoToSlide(TOTAL_SLIDES - 1);
      } else if (e.key === 'f' || e.key === 'F') {
        e.preventDefault();
        onToggleFullscreen();
      } else if (e.key === 'Escape') {
        onExitFullscreen();
      } else if (e.key >= '1' && e.key <= '9') {
        const target = parseInt(e.key, 10) - 1;
        if (target >= 0 && target < TOTAL_SLIDES) {
          e.preventDefault();
          onGoToSlide(target);
        }
      }
    };

    const handleTouchStart = (e: TouchEvent) => {
      if (e.touches.length === 1) {
        touchStartXRef.current = e.touches[0].clientX;
      }
    };

    const handleTouchEnd = (e: TouchEvent) => {
      if (touchStartXRef.current === null || e.changedTouches.length === 0) return;
      const dx = e.changedTouches[0].clientX - touchStartXRef.current;
      touchStartXRef.current = null;
      if (Math.abs(dx) > 54) {
        if (dx < 0) onNextStep();
        else onPrevStep();
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    window.addEventListener('touchstart', handleTouchStart, { passive: true });
    window.addEventListener('touchend', handleTouchEnd, { passive: true });

    return () => {
      window.removeEventListener('keydown', handleKeyDown);
      window.removeEventListener('touchstart', handleTouchStart);
      window.removeEventListener('touchend', handleTouchEnd);
    };
  }, [
    onNextStep,
    onPrevStep,
    onNextSlide,
    onPrevSlide,
    onGoToSlide,
    onToggleFullscreen,
    onExitFullscreen,
  ]);

  const maxStep = SLIDES_META[currentSlide]?.maxStep ?? 0;
  const canGoPrev = currentSlide > 0 || currentStep > 0;
  const canGoNext = currentSlide < TOTAL_SLIDES - 1 || currentStep < maxStep;

  return (
    <>
      {/* Left subtle edge click zone — steps backward through highlights & slides */}
      {canGoPrev && (
        <button
          type="button"
          aria-label={currentStep > 0 ? 'Previous highlighted step' : 'Previous slide'}
          onClick={(e) => {
            e.stopPropagation();
            onPrevStep();
          }}
          onMouseEnter={() => setHoverEdge('left')}
          onMouseLeave={() => setHoverEdge(null)}
          style={{
            position: 'fixed',
            left: 0,
            top: '12%',
            bottom: '12%',
            width: '56px',
            zIndex: 15,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'flex-start',
            paddingLeft: '16px',
            color: 'var(--text-secondary)',
            opacity: hoverEdge === 'left' ? 0.88 : 0,
            transition: 'opacity 280ms ease',
          }}
        >
          <span
            style={{
              width: '32px',
              height: '32px',
              borderRadius: '50%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              background: 'rgba(16, 39, 43, 0.58)',
              border: '1px solid rgba(131, 201, 189, 0.24)',
              backdropFilter: 'blur(8px)',
            }}
          >
            <svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.4">
              <path d="M10 3.5L5.5 8 10 12.5" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </span>
        </button>
      )}

      {/* Right subtle edge click zone — steps forward through highlights & slides */}
      {canGoNext && (
        <button
          type="button"
          aria-label={currentStep < maxStep ? 'Next highlighted step' : 'Next slide'}
          onClick={(e) => {
            e.stopPropagation();
            onNextStep();
          }}
          onMouseEnter={() => setHoverEdge('right')}
          onMouseLeave={() => setHoverEdge(null)}
          style={{
            position: 'fixed',
            right: 0,
            top: '12%',
            bottom: '12%',
            width: '56px',
            zIndex: 15,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'flex-end',
            paddingRight: '16px',
            color: 'var(--text-secondary)',
            opacity: hoverEdge === 'right' ? 0.88 : 0,
            transition: 'opacity 280ms ease',
          }}
        >
          <span
            style={{
              width: '32px',
              height: '32px',
              borderRadius: '50%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              background: 'rgba(16, 39, 43, 0.58)',
              border: '1px solid rgba(131, 201, 189, 0.24)',
              backdropFilter: 'blur(8px)',
            }}
          >
            <svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.4">
              <path d="M6 3.5L10.5 8 6 12.5" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </span>
        </button>
      )}
    </>
  );
};
