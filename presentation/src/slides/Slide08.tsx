import React from 'react';
import { SlideHeader } from '../components/SlideContainer';
import { getHighlightState, SlideProps } from '../data/slidesMeta';

interface InnovationItem {
  code: string;
  title: string;
  description: string;
}

const INNOVATIONS: InnovationItem[] = [
  {
    code: '01',
    title: 'ACCESSIBLE INTERACTION',
    description:
      'Darija voice interaction makes administrative guidance more approachable.',
  },
  {
    code: '02',
    title: 'CONNECTED WORKFLOW',
    description:
      'Procedure guidance, document processing, and validation are brought together in one experience.',
  },
  {
    code: '03',
    title: 'STRUCTURED VALIDATION',
    description:
      'Documents are checked against defined rules instead of relying only on an AI-generated answer.',
  },
  {
    code: '04',
    title: 'HUMAN OVERSIGHT',
    description:
      'Uncertain cases are flagged rather than silently treated as correct.',
  },
];

const EXPECTED_IMPACTS: string[] = [
  'Less confusion for citizens.',
  'Better-prepared applications.',
  'Earlier identification of document problems.',
  'A more accessible administrative experience.',
];

export const Slide08: React.FC<SlideProps> = ({ activeStep, onSelectStep }) => {
  const impactState = getHighlightState(activeStep, 5);
  const visionState = getHighlightState(activeStep, 6);

  const handleSelect = (e: React.MouseEvent, stepNum: number) => {
    if (activeStep !== stepNum) {
      e.stopPropagation();
      onSelectStep(stepNum);
    }
  };

  return (
    <section className="slide-inner" aria-label="Slide 8: Innovation and Impact">
      <SlideHeader
        sectionNumber="08"
        sectionLabel="Innovation and Impact"
        title="More than document processing."
        subtitle="What makes SAHLA different?"
      />

      {/* Expansive Asymmetric Content Zone: Left 4 Innovations + Right Expected Impact */}
      <div
        style={{
          flex: 1,
          display: 'grid',
          gridTemplateColumns: '1.65fr 1fr',
          gap: '3.2cqw',
          alignItems: 'stretch',
        }}
      >
        {/* Four Restrained Open Innovation Elements (Steps 1–4) */}
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(2, 1fr)',
            gridTemplateRows: 'repeat(2, 1fr)',
            gap: '2.2cqh 2.6cqw',
          }}
        >
          {INNOVATIONS.map((item, idx) => {
            const itemStep = idx + 1;
            const state = getHighlightState(activeStep, itemStep);
            const isActive = state === 'active';

            return (
              <div
                key={item.code}
                className="reveal"
                style={{
                  ['--delay' as string]: `${290 + idx * 85}ms`,
                  display: 'flex',
                }}
              >
                <div
                  className="step-item"
                  data-step-state={state}
                  onClick={(e) => handleSelect(e, itemStep)}
                  style={{
                    flex: 1,
                    padding: isActive ? '1.9cqh 1.4cqw 1.4cqh 1.4cqw' : '1.9cqh 0.4cqw 1.2cqh 0.4cqw',
                    borderRadius: isActive ? '0.45cqw' : '0',
                    borderTop: isActive
                      ? '2px solid var(--accent-highlight)'
                      : '1px solid rgba(131, 201, 189, 0.28)',
                    backgroundColor: isActive ? 'rgba(20, 48, 52, 0.64)' : 'transparent',
                    boxShadow: isActive ? '0 10px 28px rgba(5, 11, 13, 0.34)' : 'none',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '0.95cqh',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.7cqw' }}>
                    <span className="mono-index" style={{ fontSize: '0.78cqw' }}>
                      {item.code}
                    </span>
                    <h2
                      style={{
                        fontFamily: 'var(--font-display)',
                        fontSize: '1.02cqw',
                        fontWeight: 600,
                        letterSpacing: '0.07em',
                        color: isActive ? 'var(--accent-highlight)' : 'var(--text-primary)',
                        transition: 'color 340ms ease',
                      }}
                    >
                      {item.title}
                    </h2>
                  </div>
                  <p
                    style={{
                      fontFamily: 'var(--font-body)',
                      fontSize: '0.94cqw',
                      fontWeight: 300,
                      lineHeight: 1.56,
                      color: isActive ? 'var(--text-primary)' : 'var(--text-secondary)',
                      transition: 'color 340ms ease',
                    }}
                  >
                    {item.description}
                  </p>
                </div>
              </div>
            );
          })}
        </div>

        {/* Step 5: Expected Impact Column */}
        <div
          className="reveal"
          style={{
            ['--delay' as string]: '620ms',
            display: 'flex',
          }}
        >
          <aside
            className="glass-panel step-item step-surface"
            data-step-state={impactState}
            onClick={(e) => handleSelect(e, 5)}
            style={{
              flex: 1,
              padding: '2.8cqh 2.2cqw',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              borderTop: '2px solid rgba(131, 201, 189, 0.45)',
            }}
          >
            <div>
              <span
                style={{
                  fontFamily: 'var(--font-mono)',
                  fontSize: '0.74cqw',
                  letterSpacing: '0.2em',
                  textTransform: 'uppercase',
                  color: 'var(--accent-highlight)',
                  display: 'block',
                  marginBottom: '2.2cqh',
                }}
              >
                Expected Impact
              </span>

              <ul
                style={{
                  listStyle: 'none',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '2.1cqh',
                }}
              >
                {EXPECTED_IMPACTS.map((impact, idx) => (
                  <li
                    key={impact}
                    className="reveal"
                    style={{
                      ['--delay' as string]: `${680 + idx * 75}ms`,
                      display: 'flex',
                      alignItems: 'flex-start',
                      gap: '1cqw',
                    }}
                  >
                    <span
                      aria-hidden="true"
                      style={{
                        marginTop: '0.68cqh',
                        width: '0.9cqw',
                        height: '1.5px',
                        backgroundColor: 'var(--accent-highlight)',
                        flexShrink: 0,
                        opacity: 0.85,
                      }}
                    />
                    <span
                      style={{
                        fontFamily: 'var(--font-body)',
                        fontSize: '1.02cqw',
                        fontWeight: 400,
                        lineHeight: 1.44,
                        color: 'var(--text-primary)',
                      }}
                    >
                      {impact}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          </aside>
        </div>
      </div>

      {/* Step 6: Vision Statement — Strong Visual Emphasis */}
      <div
        className="reveal"
        style={{
          ['--delay' as string]: '920ms',
          marginTop: '3cqh',
        }}
      >
        <div
          className="step-item step-surface-warm"
          data-step-state={visionState}
          onClick={(e) => handleSelect(e, 6)}
          style={{
            padding: '2.6cqh 2.8cqw',
            borderRadius: '0.55cqw',
            background:
              'linear-gradient(90deg, rgba(20, 43, 48, 0.72) 0%, rgba(16, 39, 43, 0.44) 100%)',
            backdropFilter: 'blur(14px)',
            WebkitBackdropFilter: 'blur(14px)',
            border: '1px solid rgba(213, 183, 122, 0.28)',
            borderLeft: '3px solid var(--accent-warm)',
            display: 'flex',
            alignItems: 'center',
            gap: '2.4cqw',
          }}
        >
          <span
            style={{
              fontFamily: 'var(--font-mono)',
              fontSize: '0.78cqw',
              letterSpacing: '0.24em',
              textTransform: 'uppercase',
              color: 'var(--accent-warm)',
              whiteSpace: 'nowrap',
            }}
          >
            Vision
          </span>

          <span
            aria-hidden="true"
            style={{
              width: '1px',
              height: '3.2cqh',
              backgroundColor: 'rgba(213, 183, 122, 0.35)',
              flexShrink: 0,
            }}
          />

          <p
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: '1.46cqw',
              fontWeight: 500,
              lineHeight: 1.32,
              letterSpacing: '-0.015em',
              color: 'var(--text-primary)',
            }}
          >
            Make administrative procedures easier to understand, easier to prepare, and easier to navigate.
          </p>
        </div>
      </div>
    </section>
  );
};
