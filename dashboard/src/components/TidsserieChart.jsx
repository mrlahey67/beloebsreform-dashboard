import { useState, useMemo } from 'react';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ReferenceLine,
  ReferenceArea,
} from 'recharts';
import tidsserie from '../data/tidsserie.json';
import nogletal from '../data/nogletal.json';

/**
 * Interaktiv tidsserie over behandlingsgruppen og kontrolgruppen.
 * Tre serier kan slås til/fra via toggles, og reformdatoen er markeret
 * med en lodret linje.
 */

const SERIES = [
  {
    key: 'behandling',
    label: 'Behandlingsgruppe (beløbs- og fast track-ordninger)',
    color: 'var(--series-behandling)',
    defaultVisible: true,
  },
  {
    key: 'kontrol',
    label: 'Kontrolgruppe (EU/EØS-lønarbejde & selvstændige)',
    color: 'var(--series-kontrol)',
    defaultVisible: true,
  },
  {
    key: 'positivlister',
    label: 'Positivlisterne (reference)',
    color: 'var(--series-positiv)',
    defaultVisible: false,
  },
];

function formatDanishNumber(n) {
  if (n === null || n === undefined) return '';
  return n.toLocaleString('da-DK');
}

function formatMonth(dateStr) {
  const d = new Date(dateStr);
  return d.toLocaleDateString('da-DK', { month: 'short', year: '2-digit' });
}

function formatMonthLong(dateStr) {
  const d = new Date(dateStr);
  return d.toLocaleDateString('da-DK', { month: 'long', year: 'numeric' });
}

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload || !payload.length) return null;
  return (
    <div className="chart-tooltip">
      <div className="tooltip-date">{formatMonthLong(label)}</div>
      {payload.map((entry) => (
        <div key={entry.dataKey} className="tooltip-row">
          <span
            className="tooltip-swatch"
            style={{ background: entry.color }}
          />
          <span className="tooltip-label">
            {SERIES.find((s) => s.key === entry.dataKey)?.label.split(' (')[0]}
          </span>
          <span className="tooltip-value">
            {formatDanishNumber(entry.value)}
          </span>
        </div>
      ))}
    </div>
  );
}

export default function TidsserieChart() {
  const [visible, setVisible] = useState(
    Object.fromEntries(SERIES.map((s) => [s.key, s.defaultVisible])),
  );

  const toggle = (key) =>
    setVisible((v) => ({ ...v, [key]: !v[key] }));

  // Xtick: hvert 6. månedspunkt for at undgå overfyldt akse
  const ticks = useMemo(() => {
    return tidsserie
      .filter((_, i) => i % 6 === 0)
      .map((d) => d.dato);
  }, []);

  return (
    <div className="chart-block">
      <div className="chart-toggles">
        {SERIES.map((s) => (
          <button
            key={s.key}
            type="button"
            className={`chart-toggle ${visible[s.key] ? 'is-on' : ''}`}
            onClick={() => toggle(s.key)}
            aria-pressed={visible[s.key]}
          >
            <span
              className="toggle-swatch"
              style={{ background: s.color }}
            />
            {s.label}
          </button>
        ))}
      </div>

      <div className="chart-wrapper">
        <ResponsiveContainer width="100%" height={420}>
          <LineChart
            data={tidsserie}
            margin={{ top: 20, right: 30, left: 10, bottom: 10 }}
          >
            <CartesianGrid
              strokeDasharray="2 4"
              stroke="var(--color-border)"
              vertical={false}
            />
            <XAxis
              dataKey="dato"
              ticks={ticks}
              tickFormatter={formatMonth}
              stroke="var(--color-ink-subtle)"
              tick={{ fontSize: 12 }}
            />
            <YAxis
              stroke="var(--color-ink-subtle)"
              tick={{ fontSize: 12 }}
              tickFormatter={formatDanishNumber}
              width={70}
            />
            <Tooltip content={<CustomTooltip />} />

            {/* Reform-markering */}
            <ReferenceLine
              x={nogletal.reform_dato}
              stroke="var(--color-reform)"
              strokeDasharray="4 4"
              strokeWidth={1.5}
              label={{
                value: 'Reform 1. apr. 2023',
                position: 'insideTopRight',
                fill: 'var(--color-reform)',
                fontSize: 12,
                fontWeight: 600,
              }}
            />

            {SERIES.map(
              (s) =>
                visible[s.key] && (
                  <Line
                    key={s.key}
                    type="monotone"
                    dataKey={s.key}
                    stroke={s.color}
                    strokeWidth={2.2}
                    dot={false}
                    activeDot={{ r: 4 }}
                    isAnimationActive={false}
                  />
                ),
            )}
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div className="chart-caption">
        Klik på serierne ovenfor for at skjule eller vise dem. Skalaen er
        absolut (antal personer). Bemærk at kontrolgruppen er ca. 3–4 gange
        så stor som behandlingsgruppen, hvilket gør relative ændringer
        vanskelige at sammenligne visuelt — se DiD-visualiseringen længere
        nede for en normaliseret sammenligning.
      </div>
    </div>
  );
}
