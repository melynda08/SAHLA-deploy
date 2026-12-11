import React from 'react';
import { SlideHeader } from '../components/SlideContainer';
import { getHighlightState, HighlightState, SlideProps } from '../data/slidesMeta';

type ArchLayer = 'interface' | 'ai' | 'rules' | 'output';

interface ArchNode {
  step: string;
  stepNum: number;
  title: string;
  description: string;
  layer: ArchLayer;
  layerTag: string;
}

const ROW_TOP: ArchNode[] = [
  {
    step: '01',
    stepNum: 1,
    title: 'CITIZEN INPUT',
    description: 'Voice or text request.',
    layer: 'interface',
    layerTag: 'Entry',
  },
  {
    step: '02',
    stepNum: 2,
    title: 'AI ASSISTANCE',
    description: 'Understands the request and supports procedure identification.',
    layer: 'ai',
    layerTag: 'AI Assistance Layer',
  },
  {
    step: '03',
    stepNum: 3,
    title: 'ADMINISTRATIVE REQUIREMENTS',
    description: 'Determines the documents needed for the selected procedure.',
    layer: 'rules',
    layerTag: 'Deterministic Layer',
  },
];

const ROW_BOTTOM: ArchNode[] = [
  {
    step: '04',
    stepNum: 4,
    title: 'DOCUMENT PROCESSING',
    description: 'Extracts relevant information from uploaded documents.',
    layer: 'ai',
    layerTag: 'AI Assistance Layer',
  },
  {
    step: '05',
    stepNum: 5,
    title: 'VALIDATION ENGINE',
    description: 'Checks required fields, readability, expiry, and consistency.',
    layer: 'rules',
    layerTag: 'Deterministic Layer',
  },
  {
    step: '06',
    stepNum: 6,
    title: 'RESULT',
    description:
      'Validation status, warnings, and QR generation according to the validation rules.',
    layer: 'output',
    layerTag: 'Structured Output',
  },
];

function getLayerStyles(layer: ArchLayer): {
  borderColor: string;
  topAccent: string;
  badgeColor: string;
  badgeBg: string;
  background: string;
  surfaceClass: string;
} {
  switch (layer) {
    case 'ai':
      return {
        borderColor: 'rgba(131, 201, 189, 0.34)',
        topAccent: 'var(--accent-highlight)',
        badgeColor: 'var(--accent-highlight)',
        badgeBg: 'rgba(131, 201, 189, 0.1)',
        background: 'rgba(20, 48, 52, 0.56)',
        surfaceClass: 'step-surface',
      };
    case 'rules':
      return {
        borderColor: 'rgba(213, 183, 122, 0.36)',
        topAccent: 'var(--accent-warm)',
        badgeColor: 'var(--accent-warm)',
        badgeBg: 'rgba(213, 183, 122, 0.1)',
        background: 'rgba(34, 42, 40, 0.52)',
        surfaceClass: 'step-surface-warm',
      };
    case 'output':
      return {
        borderColor: 'rgba(240, 244, 241, 0.24)',
        topAccent: 'rgba(240, 244, 241, 0.72)',
        badgeColor: 'var(--text-primary)',
        badgeBg: 'rgba(240, 244, 241, 0.08)',
        background: 'rgba(20, 43, 48, 0.62)',
        surfaceClass: 'step-surface',
      };
    default:
      return {
        borderColor: 'rgba(183, 200, 197, 0.22)',
        topAccent: 'rgba(183, 200, 197, 0.55)',
        badgeColor: 'var(--text-secondary)',
        badgeBg: 'rgba(183, 200, 197, 0.08)',
        background: 'rgba(16, 39, 43, 0.44)',
        surfaceClass: 'step-surface',
      };
  }
}

const HorizontalConnector: React.FC<{ delay: number; lit: boolean }> = ({ delay, lit }) => (
  <div
    className="reveal-fade"
    aria-hidden="true"
    style={{
      ['--delay' as string]: `${delay}ms`,
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      width: '2.8cqw',
      flexShrink: 0,
    }}
  >
    <svg width="100%" height="18" viewBox="0 0 36 18" fill="none">
      <path
        d="M2 9H31"
        stroke={lit ? 'rgba(131, 201, 189, 0.92)' : 'rgba(131, 201, 189, 0.45)'}
        strokeWidth={lit ? '1.7' : '1.25'}
        pathLength={1}
        className="svg-draw-path"
        style={{ ['--delay' as string]: `${delay}ms`, transition: 'stroke 320ms ease' }}
      />
      <path
        d="M26.5 4.5L32 9L26.5 13.5"
        stroke={lit ? 'rgba(131, 201, 189, 0.96)' : 'rgba(131, 201, 189, 0.65)'}
        strokeWidth={lit ? '1.7' : '1.25'}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  </div>
);

const ArchCard: React.FC<{
  node: ArchNode;
  delay: number;
  state: HighlightState;
  onClick: (e: React.MouseEvent) => void;
}> = ({ node, delay, state, onClick }) => {
  const styles = getLayerStyles(node.layer);
  const isActive = state === 'active';

  return (
    <div
      className="reveal"
      style={{
        ['--delay' as string]: `${delay}ms`,
        flex: 1,
        display: 'flex',
      }}
    >
      <div
        className={`step-item ${styles.surfaceClass}`}
        data-step-state={state}
        onClick={onClick}
        style={{
          flex: 1,
          background: styles.background,
          backdropFilter: 'blur(12px)',
          WebkitBackdropFilter: 'blur(12px)',
          border: `1px solid ${styles.borderColor}`,
          borderTop: `2.5px solid ${styles.topAccent}`,
          borderRadius: '0.5cqw',
          padding: '2.2cqh 1.65cqw',
          display: 'flex',
          flexDirection: 'column',
          gap: '1.1cqh',
          minHeight: '19.5cqh',
        }}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: '0.6cqw',
          }}
        >
          <span
            style={{
              fontFamily: 'var(--font-mono)',
              fontSize: '0.72cqw',
              letterSpacing: '0.14em',
              color: styles.badgeColor,
            }}
          >
            {node.step}
          </span>
          <span
            style={{
              fontFamily: 'var(--font-mono)',
              fontSize: '0.62cqw',
              letterSpacing: '0.1em',
              textTransform: 'uppercase',
              color: styles.badgeColor,
              background: styles.badgeBg,
              padding: '0.32cqh 0.65cqw',
              borderRadius: '0.28cqw',
              border: `1px solid ${styles.borderColor}`,
            }}
          >
            {node.layerTag}
          </span>
        </div>

        <h2
          style={{
            fontFamily: 'var(--font-display)',
            fontSize: '1.08cqw',
            fontWeight: 600,
            letterSpacing: '0.055em',
            color: isActive ? styles.badgeColor : 'var(--text-primary)',
            lineHeight: 1.25,
            transition: 'color 340ms ease',
          }}
        >
          {node.title}
        </h2>

        <p
          style={{
            fontFamily: 'var(--font-body)',
            fontSize: '0.88cqw',
            fontWeight: 300,
            lineHeight: 1.5,
            color: isActive ? 'var(--text-primary)' : 'var(--text-secondary)',
            transition: 'color 340ms ease',
          }}
        >
          {node.description}
        </p>
      </div>
    </div>
  );
};

export const Slide06: React.FC<SlideProps> = ({ activeStep, onSelectStep }) => {
  const principleState = getHighlightState(activeStep, 7);

  const handleSelect = (e: React.MouseEvent, stepNum: number) => {
    if (activeStep !== stepNum) {
      e.stopPropagation();
      onSelectStep(stepNum);
    }
  };

  return (
    <section className="slide-inner" aria-label="Slide 6: Technical Architecture">
      {/* Header + Layer Legend */}
      <div
        style={{
          display: 'flex',
          alignItems: 'flex-end',
          justifyContent: 'space-between',
          marginBottom: '3cqh',
        }}
      >
        <SlideHeader
          sectionNumber="06"
          sectionLabel="Technical Architecture"
          title="Behind a simpler experience."
          subtitle="The SAHLA workflow."
          noMargin
        />

        {/* Clean Legend distinguishing AI Assistance vs. Deterministic Validation */}
        <div
          className="reveal"
          style={{
            ['--delay' as string]: '280ms',
            display: 'flex',
            alignItems: 'center',
            gap: '1.8cqw',
            padding: '0.85cqh 1.4cqw',
            borderRadius: '0.42cqw',
            background: 'rgba(16, 39, 43, 0.44)',
            border: '1px solid rgba(131, 201, 189, 0.14)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.55cqw' }}>
            <span
              style={{
                width: '0.62cqw',
                height: '0.62cqw',
                borderRadius: '50%',
                backgroundColor: 'var(--accent-highlight)',
              }}
            />
            <span
              style={{
                fontFamily: 'var(--font-mono)',
                fontSize: '0.7cqw',
                letterSpacing: '0.1em',
                color: 'var(--text-secondary)',
                textTransform: 'uppercase',
              }}
            >
              AI Assistance Layer
            </span>
          </div>

          <span
            style={{
              width: '1px',
              height: '1.2cqh',
              backgroundColor: 'rgba(183, 200, 197, 0.2)',
            }}
          />

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.55cqw' }}>
            <span
              style={{
                width: '0.62cqw',
                height: '0.62cqw',
                borderRadius: '1px',
                backgroundColor: 'var(--accent-warm)',
              }}
            />
            <span
              style={{
                fontFamily: 'var(--font-mono)',
                fontSize: '0.7cqw',
                letterSpacing: '0.1em',
                color: 'var(--text-secondary)',
                textTransform: 'uppercase',
              }}
            >
              Deterministic Validation Layer
            </span>
          </div>
        </div>
      </div>

      {/* Architecture Pipeline Diagram */}
      <div
        style={{
          flex: 1,
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'center',
        }}
      >
        {/* Top Row: 01 -> 02 -> 03 */}
        <div style={{ display: 'flex', alignItems: 'stretch' }}>
          <ArchCard
            node={ROW_TOP[0]}
            delay={300}
            state={getHighlightState(activeStep, 1)}
            onClick={(e) => handleSelect(e, 1)}
          />
          <HorizontalConnector delay={370} lit={activeStep === 2} />
          <ArchCard
            node={ROW_TOP[1]}
            delay={410}
            state={getHighlightState(activeStep, 2)}
            onClick={(e) => handleSelect(e, 2)}
          />
          <HorizontalConnector delay={480} lit={activeStep === 3} />
          <ArchCard
            node={ROW_TOP[2]}
            delay={520}
            state={getHighlightState(activeStep, 3)}
            onClick={(e) => handleSelect(e, 3)}
          />
        </div>

        {/* Clean Stepped Flow Connector from 03 (Top-Right) down to 04 (Bottom-Left) */}
        <div
          className="reveal-fade"
          aria-hidden="true"
          style={{
            ['--delay' as string]: '590ms',
            height: '5.4cqh',
            position: 'relative',
            width: '100%',
          }}
        >
          <svg
            viewBox="0 0 1000 54"
            preserveAspectRatio="none"
            style={{ width: '100%', height: '100%', display: 'block' }}
          >
            <path
              d="M 845,2 L 845,26 L 155,26 L 155,48"
              fill="none"
              stroke={
                activeStep === 4
                  ? 'rgba(131, 201, 189, 0.9)'
                  : 'rgba(131, 201, 189, 0.45)'
              }
              strokeWidth={activeStep === 4 ? '1.8' : '1.4'}
              pathLength={1}
              className="svg-draw-path"
              style={{ ['--delay' as string]: '580ms' }}
            />
            <path
              d="M 149,42 L 155,50 L 161,42"
              fill="none"
              stroke={
                activeStep === 4
                  ? 'rgba(131, 201, 189, 0.96)'
                  : 'rgba(131, 201, 189, 0.72)'
              }
              strokeWidth={activeStep === 4 ? '1.8' : '1.4'}
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </div>

        {/* Bottom Row: 04 -> 05 -> 06 */}
        <div style={{ display: 'flex', alignItems: 'stretch' }}>
          <ArchCard
            node={ROW_BOTTOM[0]}
            delay={640}
            state={getHighlightState(activeStep, 4)}
            onClick={(e) => handleSelect(e, 4)}
          />
          <HorizontalConnector delay={710} lit={activeStep === 5} />
          <ArchCard
            node={ROW_BOTTOM[1]}
            delay={750}
            state={getHighlightState(activeStep, 5)}
            onClick={(e) => handleSelect(e, 5)}
          />
          <HorizontalConnector delay={820} lit={activeStep === 6} />
          <ArchCard
            node={ROW_BOTTOM[2]}
            delay={860}
            state={getHighlightState(activeStep, 6)}
            onClick={(e) => handleSelect(e, 6)}
          />
        </div>
      </div>

      {/* Step 7: Key Principle Anchor */}
      <div
        className="reveal"
        style={{
          ['--delay' as string]: '940ms',
          marginTop: '2.6cqh',
        }}
      >
        <div
          className="glass-panel step-item step-surface"
          data-step-state={principleState}
          onClick={(e) => handleSelect(e, 7)}
          style={{
            padding: '2.1cqh 2.4cqw',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: '2cqw',
            borderLeft: '2.5px solid var(--accent-highlight)',
          }}
        >
          <span
            style={{
              fontFamily: 'var(--font-mono)',
              fontSize: '0.72cqw',
              letterSpacing: '0.2em',
              textTransform: 'uppercase',
              color: 'var(--accent-highlight)',
              whiteSpace: 'nowrap',
            }}
          >
            Key Principle
          </span>
          <p
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: '1.22cqw',
              fontWeight: 500,
              color: 'var(--text-primary)',
              letterSpacing: '-0.005em',
              flex: 1,
            }}
          >
            AI assists. Validation rules enforce. Humans make the final administrative decision.
          </p>
        </div>
      </div>
    </section>
  );
};
