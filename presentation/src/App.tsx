import React, { useCallback, useEffect, useRef, useState } from 'react';
import { Background } from './components/Background';
import { Navigation } from './components/Navigation';
import { ProgressIndicator } from './components/ProgressIndicator';
import { SlideContainer } from './components/SlideContainer';
import { WaveTransition } from './components/WaveTransition';
import { SLIDES_META, SlideProps, TOTAL_SLIDES } from './data/slidesMeta';
import { Slide01 } from './slides/Slide01';
import { Slide02 } from './slides/Slide02';
import { Slide03 } from './slides/Slide03';
import { Slide04 } from './slides/Slide04';
import { Slide05 } from './slides/Slide05';
import { Slide06 } from './slides/Slide06';
import { Slide07 } from './slides/Slide07';
import { Slide08 } from './slides/Slide08';
import { Slide09 } from './slides/Slide09';

const SLIDE_COMPONENTS: React.FC<SlideProps>[] = [
  Slide01,
  Slide02,
  Slide03,
  Slide04,
  Slide05,
  Slide06,
  Slide07,
  Slide08,
  Slide09,
];

interface NavState {
  slide: number;
  step: number;
}

export function App() {
  const [navState, setNavState] = useState<NavState>({ slide: 0, step: 0 });
  const [transitionDirection, setTransitionDirection] = useState<1 | -1>(1);
  const [transitionTrigger, setTransitionTrigger] = useState<number>(0);
  const [isFullscreen, setIsFullscreen] = useState<boolean>(false);

  const lastSlideSwapTimeRef = useRef<number>(0);

  const triggerSlideSwap = useCallback((dir: 1 | -1) => {
    lastSlideSwapTimeRef.current = performance.now();
    setTransitionDirection(dir);
    setTransitionTrigger((count) => count + 1);
  }, []);

  // Direct slide jump (Q&A number keys, hover pips, Home/End) -> lands cleanly on slide overview
  const goToSlide = useCallback(
    (targetIndex: number) => {
      const clamped = Math.max(0, Math.min(TOTAL_SLIDES - 1, targetIndex));
      const now = performance.now();
      if (now - lastSlideSwapTimeRef.current < 160) return;

      setNavState((prev) => {
        if (prev.slide === clamped) {
          return prev.step === 0 ? prev : { slide: clamped, step: 0 };
        }
        const dir: 1 | -1 = clamped > prev.slide ? 1 : -1;
        triggerSlideSwap(dir);
        return { slide: clamped, step: 0 };
      });
    },
    [triggerSlideSwap]
  );

  // Advance one highlight step; once on the final step, wave-transition to the next slide
  const handleNextStep = useCallback(() => {
    setNavState((prev) => {
      const maxStep = SLIDES_META[prev.slide]?.maxStep ?? 0;
      if (prev.step < maxStep) {
        return { slide: prev.slide, step: prev.step + 1 };
      }
      if (prev.slide < TOTAL_SLIDES - 1) {
        const now = performance.now();
        if (now - lastSlideSwapTimeRef.current < 180) return prev;
        triggerSlideSwap(1);
        return { slide: prev.slide + 1, step: 0 };
      }
      return prev;
    });
  }, [triggerSlideSwap]);

  // Go back one highlight step; when at step 0, wave-transition to the previous slide's final step
  const handlePrevStep = useCallback(() => {
    setNavState((prev) => {
      if (prev.step > 0) {
        return { slide: prev.slide, step: prev.step - 1 };
      }
      if (prev.slide > 0) {
        const now = performance.now();
        if (now - lastSlideSwapTimeRef.current < 180) return prev;
        const prevSlideIndex = prev.slide - 1;
        const prevMaxStep = SLIDES_META[prevSlideIndex]?.maxStep ?? 0;
        triggerSlideSwap(-1);
        return { slide: prevSlideIndex, step: prevMaxStep };
      }
      return prev;
    });
  }, [triggerSlideSwap]);

  // Whole-slide shortcuts (PageDown / PageUp / Shift+Arrows)
  const handleNextSlide = useCallback(() => {
    setNavState((prev) => {
      if (prev.slide >= TOTAL_SLIDES - 1) return prev;
      const now = performance.now();
      if (now - lastSlideSwapTimeRef.current < 180) return prev;
      triggerSlideSwap(1);
      return { slide: prev.slide + 1, step: 0 };
    });
  }, [triggerSlideSwap]);

  const handlePrevSlide = useCallback(() => {
    setNavState((prev) => {
      if (prev.slide <= 0) return prev;
      const now = performance.now();
      if (now - lastSlideSwapTimeRef.current < 180) return prev;
      triggerSlideSwap(-1);
      return { slide: prev.slide - 1, step: 0 };
    });
  }, [triggerSlideSwap]);

  // Direct click on a specific item or step dot
  const handleSelectStep = useCallback((stepNum: number) => {
    setNavState((prev) => {
      const maxStep = SLIDES_META[prev.slide]?.maxStep ?? 0;
      const clampedStep = Math.max(0, Math.min(maxStep, stepNum));
      if (prev.step === clampedStep) return prev;
      return { slide: prev.slide, step: clampedStep };
    });
  }, []);

  // Clicking on the open stage advances one highlight step (Shift+Click goes back)
  const handleStageClick = useCallback(
    (e: React.MouseEvent<HTMLDivElement>) => {
      if (e.shiftKey) {
        handlePrevStep();
      } else {
        handleNextStep();
      }
    },
    [handleNextStep, handlePrevStep]
  );

  const handleToggleFullscreen = useCallback(() => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen?.().catch(() => {});
    } else {
      document.exitFullscreen?.().catch(() => {});
    }
  }, []);

  const handleExitFullscreen = useCallback(() => {
    if (document.fullscreenElement) {
      document.exitFullscreen?.().catch(() => {});
    }
  }, []);

  useEffect(() => {
    const onFsChange = () => {
      setIsFullscreen(Boolean(document.fullscreenElement));
    };
    document.addEventListener('fullscreenchange', onFsChange);
    return () => document.removeEventListener('fullscreenchange', onFsChange);
  }, []);

  const renderSlide = useCallback(
    (index: number, step: number) => {
      const SlideComponent = SLIDE_COMPONENTS[index] ?? Slide01;
      return <SlideComponent activeStep={step} onSelectStep={handleSelectStep} />;
    },
    [handleSelectStep]
  );

  return (
    <div className="presentation-viewport" onClick={handleStageClick}>
      {/* Persistent Continuous Living Wave Background */}
      <Background
        currentSlide={navState.slide}
        transitionTrigger={transitionTrigger}
        transitionDirection={transitionDirection}
      />

      {/* Restrained edge vignette preserving wave luminosity & text contrast */}
      <div className="bg-vignette" aria-hidden="true" />

      {/* Centered Proportional 16:9 Stage with Synchronized Wave-Wake Transitions */}
      <SlideContainer>
        <WaveTransition
          slideIndex={navState.slide}
          activeStep={navState.step}
          direction={transitionDirection}
          renderSlide={renderSlide}
        />
      </SlideContainer>

      {/* Keyboard, Touch Swipe & Hover-Only Edge Click Navigation */}
      <Navigation
        currentSlide={navState.slide}
        currentStep={navState.step}
        onNextStep={handleNextStep}
        onPrevStep={handlePrevStep}
        onNextSlide={handleNextSlide}
        onPrevSlide={handlePrevSlide}
        onGoToSlide={goToSlide}
        onToggleFullscreen={handleToggleFullscreen}
        onExitFullscreen={handleExitFullscreen}
      />

      {/* Discreet Bottom Hairline Progress, Step Dots & Slide Counter */}
      <ProgressIndicator
        currentSlide={navState.slide}
        currentStep={navState.step}
        onGoToSlide={goToSlide}
        onSelectStep={handleSelectStep}
        isFullscreen={isFullscreen}
        onToggleFullscreen={handleToggleFullscreen}
      />
    </div>
  );
}

export default App;
