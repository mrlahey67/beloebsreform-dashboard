import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
} from 'recharts';
import sammensaetning from '../data/sammensaetning.json';
import nogletal from '../data/nogletal.json';

/**
 * Stacked area der viser sammensætningen af behandlingsgruppen over tid.
 * Viser hvordan den nye supplerende beløbsordning (og fast track-spor)
 * gradvist optager en stigende andel efter reformen.
 */

const SERIES = [
  {
    key: 'beloebsordningen',
    label: 'Beløbsordningen (eksisterende ordning)',
    color: 'var(--series-beloeb)',
  },
  {
    key: 'fasttrack_beloeb',
    label: 'Fast track — beløbsspor',
    color: 'var(--series-ft-beloeb)',
  },
  {
    key: 'supplerende',
    label: 'Supplerende beløbsordning (ny, 2023)',
    color: 'var(--series-supplerende)',
  },
  {
    key: 'fasttrack_suppl',
    label: 'Fast track — supplerende spor (ny, 2023)',
    color: 'var(--series-ft-suppl)',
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
  const total = payload.reduce((sum, p) => sum + (p.value || 0), 0);
  return (
    <div className="chart-tooltip">
      <div className="tooltip-date">{formatMonthLong(label)}</div>
      {[...payload].reverse().map((entry) => (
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
      <div className="tooltip-total">
        I alt: {formatDanishNumber(total)}
      </div>
    </div>
  );
}

export default function SammensaetningChart() {
  const ticks = sammensaetning
    .filter((_, i) => i % 6 === 0)
    .map((d) => d.dato);

  return (
    <div className="chart-block">
      <div className="chart-legend">
        {SERIES.map((s) => (
          <span key={s.key} className="legend-item">
            <span
              className="legend-swatch"
              style={{ background: s.color }}
            />
            {s.label}
          </span>
        ))}
      </div>

      <div className="chart-wrapper">
        <ResponsiveContainer width="100%" height={380}>
          <AreaChart
            data={sammensaetning}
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

            <ReferenceLine
              x={nogletal.reform_dato}
              stroke="var(--color-reform)"
              strokeDasharray="4 4"
              strokeWidth={1.5}
              label={{
                value: 'Reform',
                position: 'insideTopRight',
                fill: 'var(--color-reform)',
                fontSize: 12,
                fontWeight: 600,
              }}
            />

            {SERIES.map((s) => (
              <Area
                key={s.key}
                type="monotone"
                dataKey={s.key}
                stackId="1"
                stroke={s.color}
                fill={s.color}
                fillOpacity={0.85}
                isAnimationActive={false}
              />
            ))}
          </AreaChart>
        </ResponsiveContainer>
      </div>

      <div className="chart-caption">
        Den eksisterende beløbsordning (mørk navy) voksede kun beskedent
        efter reformen — den nye supplerende ordning (grøn) og det
        tilsvarende fast track-spor stod for størstedelen af væksten. Det
        peger på at reformen tiltrak ny arbejdskraft fremfor at skubbe
        eksisterende ansøgere over i den lavere lønkategori.
      </div>
    </div>
  );
}
