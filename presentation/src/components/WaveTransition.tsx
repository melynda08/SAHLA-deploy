import React, { useEffect, useRef, useState } from 'react';

export interface WaveTransitionProps {
  slideIndex: number;
  activeStep: number;
  direction: 1 | -1;
  renderSlide: (index: number, step: number) => React.ReactNode;
}

interface TransitionEntry {
  key: number;
  index: number;
  status: 'initial' | 'enter' | 'exit';
  direction: 1 | -1;
  frozenStep?: number;
}

export const WaveTransition: React.FC<WaveTransitionProps> = ({
  slideIndex,
  activeStep,
  direction,
  renderSlide,
}) => {
  const keyCounterRef = useRef(1);
  const [entries, setEntries] = useState<TransitionEntry[]>([
    { key: 0, index: slideIndex, status: 'initial', direction: 1 },
  ]);

  const activeIndexRef = useRef(slideIndex);
  const lastStepRef = useRef(activeStep);

  // Track latest step on current slide before a slide swap occurs
  useEffect(() => {
    if (slideIndex === activeIndexRef.current) {
      lastStepRef.current = activeStep;
    }
  }, [slideIndex, activeStep]);

  useEffect(() => {
    if (slideIndex === activeIndexRef.current) return;
    const prevStep = lastStepRef.current;
    activeIndexRef.current = slideIndex;
    lastStepRef.current = activeStep;

    const nextKey = keyCounterRef.current++;

    setEntries((prev) => {
      const currentActive = prev.find((e) => e.status !== 'exit');
      const nextList: TransitionEntry[] = [];
      if (currentActive) {
        nextList.push({
          ...currentActive,
          status: 'exit',
          direction,
          frozenStep: prevStep,
        });
      }
      nextList.push({
        key: nextKey,
        index: slideIndex,
        status: 'enter',
        direction,
      });
      return nextList;
    });

    const cleanupTimer = window.setTimeout(() => {
      setEntries((prev) => prev.filter((e) => e.key === nextKey));
    }, 520);

    return () => window.clearTimeout(cleanupTimer);
  }, [slideIndex, activeStep, direction]);

  return (
    <div style={{ position: 'relative', width: '100%', height: '100%' }}>
      {entries.map((entry) => {
        let animClass = 'slide-layer';
        if (entry.status === 'initial') {
          animClass += ' slide-layer--enter-initial';
        } else if (entry.status === 'enter') {
          animClass +=
            entry.direction > 0
              ? ' slide-layer--enter-forward'
              : ' slide-layer--enter-backward';
        } else {
          animClass +=
            entry.direction > 0
              ? ' slide-layer--exit-forward'
              : ' slide-layer--exit-backward';
        }

        const stepToRender =
          entry.status === 'exit' ? (entry.frozenStep ?? 0) : activeStep;

        return (
          <div
            key={entry.key}
            className={animClass}
            aria-hidden={entry.status === 'exit'}
          >
            {renderSlide(entry.index, stepToRender)}
          </div>
        );
      })}
    </div>
  );
};
