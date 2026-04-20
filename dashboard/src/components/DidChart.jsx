import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
} from 'recharts';
import didIndeks from '../data/did_indeks.json';
import nogletal from '../data/nogletal.json';

/**
 * DiD-visualiseringen. Begge grupper indekseres til 100 ved marts 2023
 * (månd før reformen) så deres vækst kan sammenlignes direkte.
 * Forskellen mellem linjerne efter reformen er den observerede effekt,
 * som matcher DiD-estimatet fra regressionen.
 */

function formatMonth(dateStr) {
  const d = new Date(dateStr);
  return d.toLocaleDateString('da-DK', { month: 'short', year: '2-digit' });
}

function formatMonthLong(dateStr) {
  const d = new Date(dateStr);
  return d.toLocaleDateString('da-DK', { month: 'long', year: 'numeric' });
}

function formatIdx(n) {
  if (n === null || n === undefined) return '';
  return n.toLocaleString('da-DK', {
    minimumFractionDigits: 1,
    maximumFractionDigits: 1,
  });
}

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload || !payload.length) return null;
  const behandling = payload.find((p) => p.dataKey === 'behandling_idx');
  const kontrol = payload.find((p) => p.dataKey === 'kontrol_idx');
  const diff =
    behandling && kontrol ? (behandling.value - kontrol.value).toFixed(1) : null;

  return (
    <div className="chart-tooltip">
      <div className="tooltip-date">{formatMonthLong(label)}</div>
      {behandling && (
        <div className="tooltip-row">
          <span
            className="tooltip-swatch"
            style={{ background: behandling.color }}
          />
          <span className="tooltip-label">Behandlingsgruppe</span>
          <span className="tooltip-value">{formatIdx(behandling.value)}</span>
        </div>
      )}
      {kontrol && (
        <div className="tooltip-row">
          <span
            className="tooltip-swatch"
            style={{ background: kontrol.color }}
          />
          <span className="tooltip-label">Kontrolgruppe</span>
          <span className="tooltip-value">{formatIdx(kontrol.value)}</span>
        </div>
      )}
      {diff !== null && (
        <div className="tooltip-total">
          Forskel: {diff > 0 ? '+' : ''}
          {formatIdx(Number(diff))} point
        </div>
      )}
    </div>
  );
}

export default function DidChart() {
  const ticks = didIndeks
    .filter((_, i) => i % 6 === 0)
    .map((d) => d.dato);

  return (
    <div className="chart-block">
      <div className="chart-legend">
        <span className="legend-item">
          <span
            className="legend-swatch"
            style={{ background: 'var(--series-behandling)' }}
          />
          Behandlingsgruppe (indeks, marts 2023 = 100)
        </span>
        <span className="legend-item">
          <span
            className="legend-swatch"
            style={{ background: 'var(--series-kontrol)' }}
          />
          Kontrolgruppe (indeks, marts 2023 = 100)
        </span>
      </div>

      <div className="chart-wrapper">
        <ResponsiveContainer width="100%" height={420}>
          <LineChart
            data={didIndeks}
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
              width={50}
              domain={['auto', 'auto']}
            />
            <Tooltip content={<CustomTooltip />} />

            <ReferenceLine
              y={100}
              stroke="var(--color-ink-subtle)"
              strokeDasharray="2 4"
              strokeWidth={1}
            />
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

            <Line
              type="monotone"
              dataKey="behandling_idx"
              stroke="var(--series-behandling)"
              strokeWidth={2.4}
              dot={false}
              activeDot={{ r: 4 }}
              isAnimationActive={false}
            />
            <Line
              type="monotone"
              dataKey="kontrol_idx"
              stroke="var(--series-kontrol)"
              strokeWidth={2.4}
              dot={false}
              activeDot={{ r: 4 }}
              isAnimationActive={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div className="chart-caption">
        Begge grupper er indekseret til 100 i marts 2023 — måneden før
        reformen. Behandlingsgruppen steg en smule hurtigere end kontrolgruppen
        allerede før reformen, så antagelsen om parallelle trends er ikke
        fuldt opfyldt. Efter april 2023 divergerer kurverne markant og afstanden
        svarer til DiD-estimatet på{' '}
        <strong>+{nogletal.did.estimat_indekspoint.toString().replace('.', ',')} indekspoint</strong>.
        Den differentierede vækst er stor nok til at den ikke alene kan
        forklares af præ-trend-forskellen.
      </div>
    </div>
  );
}
